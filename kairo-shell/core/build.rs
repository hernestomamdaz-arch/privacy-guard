// Compila la biblioteca de color en C++ (native/) y la enlaza estáticamente.
fn main() {
    let native = std::path::Path::new("../native");
    cc::Build::new()
        .cpp(true)
        .std("c++17")
        .file(native.join("src/palette.cpp"))
        .include(native.join("include"))
        .flag_if_supported("-Wall")
        .flag_if_supported("-Wextra")
        .opt_level(2)
        .compile("kairo_color");

    println!("cargo:rerun-if-changed=../native/src/palette.cpp");
    println!("cargo:rerun-if-changed=../native/include/kairo_color.h");
}
