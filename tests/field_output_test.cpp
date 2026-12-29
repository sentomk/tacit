#include <tacit/bn254/fields.hpp>

#include <gtest/gtest.h>

#include <iomanip>
#include <sstream>

namespace {
using namespace tacit::bn254;

TEST(FieldOutput, OrdinaryResidues) {
  EXPECT_EQ(Fp::zero().to_hex(), "0x0");
  EXPECT_EQ(Fr::one().to_hex(), "0x1");
  EXPECT_EQ((-Fp::one()).to_hex(),
            "0x30644e72e131a029b85045b68181585d97816a916871ca8d3c208c16d87cfd46");
  EXPECT_EQ(Fr::from_limbs({0, 1, 0, 0}).to_hex(), "0x10000000000000000");
}

TEST(FieldOutput, StreamStateAndGoogleTest) {
  std::ostringstream out;
  out << std::uppercase << std::hex << Fp::from_u64(42) << ' ' << 42;
  EXPECT_EQ(out.str(), "0x2a 2A");
  EXPECT_EQ(::testing::PrintToString(Fr::from_u64(42)), "0x2a");
}

TEST(FieldOutput, TowerCoefficientOrder) {
  const Fp2 pair{Fp::one(), Fp::from_u64(2)};
  const Fp6 triple{pair, Fp2::zero(), Fp2::one()};
  EXPECT_EQ(pair.to_hex(), "(0x1, 0x2)");
  EXPECT_EQ(triple.to_hex(), "((0x1, 0x2), (0x0, 0x0), (0x1, 0x0))");
  const Fp12 value{triple, Fp6::zero()};
  EXPECT_EQ(::testing::PrintToString(value),
            "(" + triple.to_hex() + ", " + Fp6::zero().to_hex() + ")");
}
} // namespace
