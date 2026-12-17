from __future__ import annotations

import numpy as np

from rotation import (
    dense_hadamard, fwht, fwht_blocks, restore_hidden, restore_hidden_dense,
    rotate_linear_pair, rotation_equivalence_error,
)


def test_hadamard_orthogonal_and_fwht_matches_dense():
    rng = np.random.default_rng(0)
    h = dense_hadamard(64)
    assert np.allclose(h @ h.T, np.eye(64), atol=1e-12)
    x = rng.standard_normal((3, 7, 64))
    dense = x @ h.T
    fast = fwht(x)
    assert np.allclose(fast, dense, atol=1e-12)
    # unnormalized convention
    h_un = dense_hadamard(16, normalize=False)
    assert h_un[0, 0] == 1 and np.array_equal(h_un[1], np.array([1, -1] * 8))


def test_block_fwht_768():
    rng = np.random.default_rng(1)
    x = rng.standard_normal((2, 5, 768))
    blocks = fwht_blocks(x, 256)
    ref = np.concatenate([x[..., :256] @ dense_hadamard(256).T,
                          x[..., 256:512] @ dense_hadamard(256).T,
                          x[..., 512:] @ dense_hadamard(256).T], axis=-1)
    assert np.allclose(blocks, ref, atol=1e-11)


def test_restore_hidden_fast_matches_dense():
    rng = np.random.default_rng(2)
    q = rng.integers(0, 256, size=(1, 14, 768), dtype=np.uint8)
    gamma = rng.uniform(-2, 2, size=(768,)).astype(np.float32)
    fast = restore_hidden(q, 0.04600807651877403, gamma, valid=9)
    dense = restore_hidden_dense(q, 0.04600807651877403, gamma, valid=9)
    assert fast.shape == (1, 9, 768) and fast.dtype == np.float32
    assert np.max(np.abs(fast - dense)) < 1e-5
    assert np.allclose(fast, dense, atol=1e-5, rtol=1e-5)


def test_rotation_equivalence_on_linear_layer():
    rng = np.random.default_rng(3)
    for n in (16, 64):
        h = dense_hadamard(n)
        x = rng.standard_normal((4, n))
        w = rng.standard_normal((n, 10))
        err = rotation_equivalence_error(x, w, h)
        assert err["rel_l2"] < 1e-12 and err["max_abs"] < 1e-10
        xr, wr = rotate_linear_pair(x, w, h)
        assert xr.shape == x.shape and wr.shape == w.shape


def test_fwht_rejects_non_power_of_two():
    import pytest
    with pytest.raises(ValueError):
        fwht(np.zeros((2, 12)))
    with pytest.raises(ValueError):
        fwht_blocks(np.zeros((2, 700)), 256)
