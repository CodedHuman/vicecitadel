use std::{
    env, fs,
    path::{Path, PathBuf},
    process::Command,
};

fn run(command: &mut Command, step: &str) {
    let status = command
        .status()
        .unwrap_or_else(|err| panic!("{step}: {err}"));
    assert!(status.success(), "{step} failed ({status})");
}

fn main() {
    println!("cargo:rerun-if-changed=build.rs");
    println!("cargo:rerun-if-changed=.gitmodules");
    if env::var("CARGO_CFG_TARGET_OS").as_deref() != Ok("windows") {
        return;
    }

    let root = PathBuf::from(env::var_os("CARGO_MANIFEST_DIR").unwrap());
    let upstream = root.join("upstream/minivi");
    let out = PathBuf::from(env::var_os("OUT_DIR").unwrap());
    // Cargo puts OUT_DIR at <profile>/build/<package-hash>/out.
    let profile_dir = out.ancestors().nth(3).expect("Cargo profile directory");
    let runner = profile_dir.join("victory.exe");
    println!("cargo:rerun-if-changed={}", upstream.display());
    println!("cargo:rerun-if-changed={}", runner.display());
    println!("cargo:rerun-if-env-changed=CARGO_ENCODED_RUSTFLAGS");

    let index = Command::new("git")
        .current_dir(&root)
        .args(["rev-parse", "--path-format=absolute", "--git-path", "index"])
        .output()
        .expect("Git is needed to locate the pinned MiniVI submodule");
    assert!(index.status.success(), "Build ViceCitadel from a Git checkout");
    println!(
        "cargo:rerun-if-changed={}",
        String::from_utf8_lossy(&index.stdout).trim_end()
    );
    run(
        Command::new("git").current_dir(&root).args([
            "submodule",
            "update",
            "--init",
            "--checkout",
            "--",
            "upstream/minivi",
        ]),
        "Checking out pinned MiniVI",
    );

    let target = env::var("TARGET").expect("Cargo build target");
    // A separate target directory avoids taking the outer Cargo build's lock.
    let build_dir = profile_dir.join("minivi-build");
    let mut cargo = Command::new("cargo");
    cargo.current_dir(&upstream)
        // Let rustup read MiniVI's rust-toolchain.toml, even when the launcher
        // invokes the outer Cargo with an explicit +stable toolchain.
        .env_remove("RUSTUP_TOOLCHAIN")
        .env_remove("RUSTC")
        .args(["build", "--locked", "--release", "--bin", "MiniVI", "--target"])
        .arg(&target)
        .arg("--target-dir")
        .arg(&build_dir);

    // On Windows 10 the launcher can inject its Agility SDK exports before the
    // submodule exists. MiniVI already exports those symbols itself.
    if env::var("CARGO_ENCODED_RUSTFLAGS")
        .is_ok_and(|flags| flags.contains("agility-exports-") && flags.contains("D3D12SDKVersion"))
    {
        cargo.env_remove("CARGO_ENCODED_RUSTFLAGS");
    }
    run(&mut cargo, "Building MiniVI");

    let built = build_dir.join(target).join("release").join("MiniVI.exe");
    install_runner(&built, &runner);
}

fn install_runner(built: &Path, runner: &Path) {
    let executable = fs::read(built).expect("Reading built MiniVI executable");
    if fs::read(runner).is_ok_and(|installed| installed == executable) {
        return;
    }
    let temporary = runner.with_extension("exe.tmp");
    fs::write(&temporary, executable).expect("Staging the MiniVI executable for Americas Launcher");
    fs::rename(temporary, runner)
        .expect("Installing victory.exe; close the running game if the file is in use");
}
