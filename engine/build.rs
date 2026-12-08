// Compila la biblioteca nativa (C + C++) y la enlaza estaticamente en el motor.
fn main() {
    let native = std::path::Path::new("../native");
    println!("cargo:rerun-if-changed=../native");

    cc::Build::new()
        .file(native.join("c/file_parser.c"))
        .include(native.join("include"))
        .flag_if_supported("-std=c11")
        .warnings(true)
        .compile("pg_native_c");

    cc::Build::new()
        .cpp(true)
        .file(native.join("cpp/binary_analyzer.cpp"))
        .include(native.join("include"))
        .flag_if_supported("-std=c++17")
        .warnings(true)
        .compile("pg_native_cpp");

    // log2() de la libm en Linux
    if std::env::var("CARGO_CFG_TARGET_OS").as_deref() == Ok("linux") {
        println!("cargo:rustc-link-lib=m");
    }
}
