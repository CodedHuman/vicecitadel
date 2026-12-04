use std::{
    env,
    ffi::OsString,
    fs,
    path::{Path, PathBuf},
    process::Command,
};

fn run(command: &mut Command, step: &str) {
    let status = command
        .status()
        .unwrap_or_else(|err| panic!("{step}: {err}"));
    assert!(status.success(), "{step} failed ({status})");
}

fn output(command: &mut Command, step: &str) -> String {
    let result = command
        .output()
        .unwrap_or_else(|err| panic!("{step}: {err}"));
    assert!(
        result.status.success(),
        "{step}: {}",
        String::from_utf8_lossy(&result.stderr)
    );
    String::from_utf8(result.stdout)
        .expect("Git output is UTF-8")
        .trim_end()
        .to_owned()
}

fn prepare_minivi(upstream: &Path, target_dir: &Path, patch: &Path) -> (PathBuf, String) {
    let revision = output(
        Command::new("git").current_dir(upstream).args(["rev-parse", "HEAD"]),
        "Reading MiniVI revision",
    );
    let patch_id = output(
        Command::new("git").current_dir(upstream).arg("hash-object").arg(patch),
        "Hashing MiniVI patch",
    );
    let version = format!("{}-vc-{}", &revision[..7], &patch_id[..7]);
    let source = target_dir.join("minivi-source").join(&version);
    let prepared = source.join(".prepared");
    if prepared.is_file() {
        return (source, version);
    }

    // Use a separate index to apply the patch to Git's canonical bytes even
    // if the user's Windows checkout has CRLF line endings.
    let scratch_index = PathBuf::from(env::var_os("OUT_DIR").expect("Cargo output directory"))
        .join("minivi.index");
    let git = || {
        let mut command = Command::new("git");
        command.current_dir(upstream).env("GIT_INDEX_FILE", &scratch_index);
        command
    };
    run(
        git().args(["read-tree", "--reset", &revision]),
        "Preparing a separate MiniVI index",
    );
    run(
        git().args(["apply", "--cached", "--whitespace=nowarn", "--"]).arg(patch),
        "Applying the ViceCitadel texture queue patch",
    );
    fs::create_dir_all(&source).expect("Creating a patched MiniVI source directory");
    let mut prefix = OsString::from("--prefix=");
    prefix.push(&source);
    prefix.push("/");
    run(
        git().args(["checkout-index", "--all", "--force"]).arg(prefix),
        "Writing patched MiniVI source",
    );
    fs::write(prepared, version.as_bytes()).expect("Recording the prepared MiniVI source");
    (source, version)
}

fn main() {
    println!("cargo:rerun-if-changed=build.rs");
    println!("cargo:rerun-if-changed=.gitmodules");
    if env::var("CARGO_CFG_TARGET_OS").as_deref() != Ok("windows") {
        return;
    }

    let root = PathBuf::from(env::var_os("CARGO_MANIFEST_DIR").unwrap());
    let upstream = root.join("upstream/minivi");
    let target_dir = root.join("target");
    let patch = root.join("patches/minivi-texture-queue.patch");
    // Americas Launcher looks here even if Cargo stores intermediates elsewhere.
    let runner = target_dir.join("release").join("victory.exe");
    println!("cargo:rerun-if-changed={}", upstream.display());
    println!("cargo:rerun-if-changed={}", patch.display());
    println!("cargo:rerun-if-changed={}", runner.display());
    println!("cargo:rerun-if-env-changed=CARGO_ENCODED_RUSTFLAGS");

    let index = output(
        Command::new("git").current_dir(&root).args(["rev-parse", "--path-format=absolute", "--git-path", "index"]),
        "Locating the Git index",
    );
    println!("cargo:rerun-if-changed={index}");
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

    let (source, version) = prepare_minivi(&upstream, &target_dir, &patch);
    let target = env::var("TARGET").expect("Cargo build target");
    // A separate target directory avoids taking the outer Cargo build's lock.
    let build_dir = target_dir.join("minivi-build");
    let mut cargo = Command::new("cargo");
    cargo.current_dir(&source)
        // Let rustup read MiniVI's rust-toolchain.toml, even when the launcher
        // invokes the outer Cargo with an explicit +stable toolchain.
        .env_remove("RUSTUP_TOOLCHAIN")
        .env_remove("RUSTC")
        .env("MINIVI_BUILD_VERSION", version)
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
    println!("cargo:warning=Americas Launcher runner: {}", runner.display());
}

fn install_runner(built: &Path, runner: &Path) {
    let executable = fs::read(built).expect("Reading built MiniVI executable");
    if fs::read(runner).is_ok_and(|installed| installed == executable) {
        return;
    }
    fs::create_dir_all(runner.parent().expect("Runner output directory"))
        .expect("Creating the Americas Launcher runner directory");
    let temporary = runner.with_extension(format!("exe.{}.tmp", std::process::id()));
    fs::write(&temporary, executable).expect("Staging the MiniVI executable for Americas Launcher");
    if let Err(error) = fs::rename(&temporary, runner) {
        let _ = fs::remove_file(temporary);
        panic!("Installing victory.exe; close the running game if the file is in use: {error}");
    }
}
