#include <tacit/bn254/g1.hpp>

#include <gtest/gtest.h>

#include <random>
#include <type_traits>

namespace {
using namespace tacit::bn254;

template <typename F> auto sample(std::mt19937_64 &rng) -> F {
  if constexpr (std::is_same_v<F, Fp> || std::is_same_v<F, Fr>) {
    return F::from_limbs({rng(), rng(), rng(), rng()});
  } else if constexpr (std::is_same_v<F, Fp2>) {
    return {sample<Fp>(rng), sample<Fp>(rng)};
  } else if constexpr (std::is_same_v<F, Fp6>) {
    return {sample<Fp2>(rng), sample<Fp2>(rng), sample<Fp2>(rng)};
  } else {
    static_assert(std::is_same_v<F, Fp12>);
    return {sample<Fp6>(rng), sample<Fp6>(rng)};
  }
}

template <typename F> class FieldLaws : public ::testing::Test {};
using Fields = ::testing::Types<Fp, Fr, Fp2, Fp6, Fp12>;
TYPED_TEST_SUITE(FieldLaws, Fields);

TYPED_TEST(FieldLaws, RingAndInverse) {
  using F = TypeParam;
  std::mt19937_64 rng{254};
  const auto zero = F::zero();
  const auto one = F::one();
  for (int i = 0; i < 35; ++i) {
    SCOPED_TRACE(i);
    const auto a = i == 0 ? zero : i == 1 ? one : i == 2 ? -one : sample<F>(rng);
    const auto b = sample<F>(rng);
    const auto c = sample<F>(rng);
    EXPECT_EQ(a + b, b + a);
    EXPECT_EQ(a * b, b * a);
    EXPECT_EQ((a + b) + c, a + (b + c));
    EXPECT_EQ((a * b) * c, a * (b * c));
    EXPECT_EQ(a * (b + c), a * b + a * c);
    EXPECT_EQ(a + zero, a);
    EXPECT_EQ(a + (-a), zero);
    EXPECT_EQ((a - b) + b, a);
    EXPECT_EQ(a * one, a);
    EXPECT_EQ(a * zero, zero);
    EXPECT_EQ(a.square(), a * a);
    const auto inv = a.inverse();
    ASSERT_EQ(inv.has_value(), a != zero);
    if (inv)
      EXPECT_EQ(a * *inv, one);
  }
}

TEST(G1Laws, GroupAndScalarAction) {
  std::mt19937_64 rng{196};
  const auto g = G1::generator();
  const auto id = G1::identity();
  EXPECT_EQ(g * Fr::zero(), id);
  EXPECT_EQ(g * (-Fr::one()), -g);
  for (int i = 0; i < 10; ++i) {
    SCOPED_TRACE(i);
    const auto a = sample<Fr>(rng);
    const auto b = sample<Fr>(rng);
    const auto p = i == 0 ? id : g * sample<Fr>(rng);
    const auto q = g * a;
    const auto r = g * b;
    EXPECT_TRUE((p + q).is_on_curve());
    EXPECT_EQ(p + id, p);
    EXPECT_EQ(id + p, p);
    EXPECT_EQ(p + (-p), id);
    EXPECT_EQ(p + q, q + p);
    EXPECT_EQ((p + q) + r, p + (q + r));
    EXPECT_EQ(p + p, p.doubled());
    EXPECT_EQ(p + q.to_affine(), p + q);
    EXPECT_EQ((p - q) + q, p);
    EXPECT_EQ(p * Fr::one(), p);
    EXPECT_EQ(p * (a + b), p * a + p * b);
    EXPECT_EQ((p * a) * b, p * (a * b));
    EXPECT_EQ((p + q) * b, p * b + q * b);
  }
}
} // namespace
