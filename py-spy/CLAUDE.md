# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

py-spy is a sampling profiler for Python written in Rust. It reads a target Python process's memory from the outside (no code injected, target is not restarted) and reconstructs Python stacks from the interpreter's internal structs. It ships as a CLI binary (also packaged as a Python wheel via maturin with `bindings = "bin"`) and as a Rust library (`py_spy::PythonSpy`).

## Commands

```bash
cargo build                                        # debug CLI at target/debug/py-spy
cargo build --release --examples                   # what CI builds
cargo build --release --lib --no-default-features  # library only, without the `cli` feature deps (clap, inferno, ...)
cargo test --release                               # unit + Rust integration tests (CI also needs numpy installed for some tests)
cargo test --lib                                   # unit tests only
cargo test --release --test integration_test test_busy_loop   # single Rust integration test
cargo fmt && cargo check                           # pre-commit hooks (plus codespell, prettier for YAML)

# Python CLI-level tests: need a built `py-spy` on PATH
pip install numpy>=2
python tests/integration_test.py                   # or: python tests/integration_test.py TestPyspy.test_<name>
```

Running the CLI: `py-spy record -o out.svg -- python script.py`, `py-spy top --pid N`, `py-spy dump --pid N [--locals]`. Output formats for `record`: `-f flamegraph|speedscope|raw|chrometrace`.

### Root / permission gotchas

- **macOS requires root** for every CLI command (`pyspy_main` exits early otherwise). The Rust integration tests in `tests/integration_test.rs` **silently return (pass) when not root on macOS**, so a green `cargo test` on a Mac without sudo has not exercised them. CI runs the Python tests with `sudo "PATH=$PATH" python tests/integration_test.py` on macOS.
- On Linux, attaching to a non-child process needs ptrace permission (root or `CAP_SYS_PTRACE`). To exercise real profiling from a Mac without sudo, build and run inside Docker: `docker run --rm --cap-add SYS_PTRACE -v $PWD:/src rust:latest ...` (install `python3` in the container; use a separate `CARGO_TARGET_DIR` so the host `target/` isn't clobbered).
- `--native` stack unwinding (`unwind` cfg) is only enabled by `build.rs` on x86_64/arm/aarch64 Linux and x86_64/aarch64 Windows; Linux builds need `libunwind-dev`.

## Architecture

Request flow: `main.rs` (`pyspy_main`) → `Config::from_commandline` (`config.rs`, clap) → `run_spy_command` dispatches `dump` (`dump.rs`), `record` (`record_samples`), `top` (`sample_console` + `console_viewer.rs`). If a program is given instead of `--pid`, py-spy spawns it as a child. On Linux `--core` goes through `coredump.rs` instead of a live process.

**Attaching (`python_spy.rs`, `PythonSpy::new`)**
1. `remoteprocess::Process::new(pid)` — cross-platform remote memory reads / thread listing / process locking (external crate).
2. `PythonProcessInfo::new` (`python_process_info.rs`) — parses memory maps and the python binary / libpython (`binary_parser.rs`, via goblin) to find symbols.
3. `get_python_version` — from symbols/binary, falling back to scanning memory.
4. `PythonProcessLayout::new` — locates `PyInterpreterState` (via `_PyRuntime`/`interp_head` symbols, or by scanning BSS for something that validates as an interpreter).

**Version handling — the key cross-cutting design.** CPython's internal struct layouts differ per version, so:
- `src/python_bindings/vX_Y_Z.rs` are bindgen-generated struct definitions for one representative version each (`...t.rs` = free-threaded builds). Regenerate with `generate_bindings.py` (needs a CPython checkout and `bindgen`); don't hand-edit them.
- `python_interpreters.rs` defines traits (`InterpreterState`, `ThreadState`, `FrameObject`, `CodeObject`, `StringObject`, ...) implemented for each binding module, and the `dispatch_by_version!` macro that maps a runtime `Version` (+ free-threaded flag) to the right generic instantiation. Adding support for a new Python version means: new bindings file, trait impls, a new arm in `dispatch_by_version!` (and anything else matching on version, e.g. in `python_process_info.rs` / `python_threading.rs`), and adding the version to the CI matrix (`ci/update_python_test_versions.py` regenerates the matrix in `.github/workflows/build.yml`).
- Generic code (`stack_trace.rs`, `python_data_access.rs` for reading remote str/int/dict/etc. for `--locals`) is written against these traits and is monomorphized per version.

**Sampling (`python_spy.rs::_get_stack_traces`)**: get per-thread OS activity → optionally lock (pause) the process (`--nonblocking` skips this) → walk the `PyThreadState` linked list from the interpreter → identify the GIL holder → for each thread `stack_trace::get_stack_trace` walks frames reading code objects, filenames, line numbers. Optional extras: native frames merged in (`native_stack_trace.rs`), Cython line mapping (`cython.rs`), thread names via `python_threading.rs`, OS thread id mapping (per-OS `_get_os_thread_id`).

**`sampler.rs`**: background thread(s) drive sampling on a `timer.rs` schedule and send `Sample`s over a channel; with `--subprocesses` it polls for child processes and spawns one `PythonSpyThread` per Python process. Consumers in `main.rs` aggregate samples into the output writers: `flamegraph.rs` (inferno SVG / raw collapsed stacks), `speedscope.rs`, `chrometrace.rs`.

**Tests**: `tests/integration_test.rs` uses `py_spy::PythonSpy` directly against scripts in `tests/scripts/`; `tests/integration_test.py` drives the CLI (`record -f speedscope` then parses the JSON). Unit tests for binary parsing / interpreter discovery use fixtures from the `py-spy-testdata` dev-dependency. `ci/testdata` holds Cython fixtures.

## Release

Version is bumped with bumpversion (`setup.cfg`), which updates `Cargo.toml` and `Cargo.lock` together.
