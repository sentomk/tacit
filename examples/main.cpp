#include <tacit/bn254/g1.hpp>

#include <iostream>
#include <string_view>

namespace {
template <typename Field> void show_field(std::string_view name) {
  const auto a = Field::from_u64(7);
  const auto b = Field::from_u64(3);
  std::cout << name << " (a = " << a << ", b = " << b << ")\n"
            << "  a + b = " << a + b << '\n'
            << "  a - b = " << a - b << '\n'
            << "  a * b = " << a * b << '\n';
  // Zero has no multiplicative inverse.
  if (const auto inverse = a.inverse()) {
    std::cout << "  a^-1 = " << *inverse << "\n  a * a^-1 = " << a * *inverse << '\n';
  }
}
} // namespace

auto main() -> int {
  using namespace tacit::bn254;
  show_field<Fp>("Fp");
  show_field<Fr>("Fr");

  // G1 uses Fr scalars and Fp coordinates.
  const auto point = (G1::generator() * Fr::from_u64(3)).to_affine();
  std::cout << "G1: 3 * G = (" << point.x << ", " << point.y << ")\n";
}
