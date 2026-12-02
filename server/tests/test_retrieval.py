import pytest
from retrieval import dot_product, magnitude, cosine_similarity


def test_dot_product_returns_expected_values_given_valid_input():
    expected = 50
    result = dot_product([3,4],[6,8])
    assert result == expected


def test_magnitude_returns_expected_value_given_valid_input():
    expected = 5
    result = magnitude([3,4])
    assert result == expected


def test_cosine_similarity_returns_valid_positive_negative_and_neutral_values():
    
    expected = 0
    result = cosine_similarity([1,0],[0,1])
    assert result == expected

    expected = 1
    result = cosine_similarity([1,2],[1,2])
    assert result == pytest.approx(expected)

    expected = 1
    result = cosine_similarity([3,4],[6,8])
    assert result == expected

    expected = -1
    result = cosine_similarity([1,0],[-1,0])
    assert result == expected


def test_cosine_similarity_is_reversible():
    a = [8,5]
    b = [0.1,6.8]
    assert cosine_similarity(a,b) == cosine_similarity(b,a)