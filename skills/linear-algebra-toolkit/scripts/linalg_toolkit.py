#!/usr/bin/env python3
"""Linear Algebra Toolkit — QR, LU, Cholesky, Eigen, SVD, and more."""

import argparse
import json
import sys

import numpy as np
import scipy.linalg as la


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def parse_matrix(s: str) -> np.ndarray:
    """Parse a JSON string into a numpy array."""
    return np.array(json.loads(s), dtype=float)


def parse_vector(s: str) -> np.ndarray:
    """Parse a JSON string into a 1-D numpy array."""
    return np.array(json.loads(s), dtype=float)


def fmt(arr: np.ndarray, decimals: int = 6) -> str:
    """Pretty-print a numpy array."""
    return np.array2string(arr, precision=decimals, suppress_small=True, separator="  ")


def section(title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


def verify(label: str, actual: np.ndarray, expected: np.ndarray, tol: float = 1e-10) -> None:
    """Print reconstruction error."""
    err = np.linalg.norm(actual - expected)
    status = "PASS" if err < tol else "FAIL"
    print(f"\n  [{status}] {label}  (error = {err:.2e})")


# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------

def cmd_qr(args: argparse.Namespace) -> None:
    """QR decomposition: A = QR."""
    A = parse_matrix(args.matrix)
    section("QR Decomposition")
    print(f"\nA =\n{fmt(A)}")

    Q, R = np.linalg.qr(A)
    print(f"\nQ (orthogonal) =\n{fmt(Q)}")
    print(f"\nR (upper triangular) =\n{fmt(R)}")

    verify("Q^T Q = I", Q.T @ Q, np.eye(Q.shape[1]))
    verify("QR = A", Q @ R, A)


def cmd_lu(args: argparse.Namespace) -> None:
    """LU decomposition with partial pivoting: PA = LU."""
    A = parse_matrix(args.matrix)
    section("LU Decomposition (with pivoting)")
    print(f"\nA =\n{fmt(A)}")

    P, L, U = la.lu(A)
    print(f"\nP (permutation) =\n{fmt(P)}")
    print(f"\nL (lower triangular) =\n{fmt(L)}")
    print(f"\nU (upper triangular) =\n{fmt(U)}")

    verify("P @ L @ U = A", P @ L @ U, A)


def cmd_cholesky(args: argparse.Namespace) -> None:
    """Cholesky decomposition: A = L L^T (for positive definite A)."""
    A = parse_matrix(args.matrix)
    section("Cholesky Decomposition")
    print(f"\nA =\n{fmt(A)}")

    # Check symmetry
    if not np.allclose(A, A.T):
        print("\n  [ERROR] Matrix is not symmetric. Cholesky requires a symmetric matrix.")
        sys.exit(1)

    # Check positive definiteness via eigenvalues
    eigenvalues = np.linalg.eigvalsh(A)
    print(f"\nEigenvalues = {fmt(eigenvalues)}")
    if np.any(eigenvalues <= 0):
        print("\n  [ERROR] Matrix is NOT positive definite. Cholesky decomposition not possible.")
        sys.exit(1)
    print("  Matrix is positive definite.")

    L = np.linalg.cholesky(A)
    print(f"\nL (lower triangular) =\n{fmt(L)}")

    verify("L L^T = A", L @ L.T, A)


def cmd_eigen(args: argparse.Namespace) -> None:
    """Eigenvalues and eigenvectors: Av = lambda v."""
    A = parse_matrix(args.matrix)
    section("Eigenvalue Decomposition")
    print(f"\nA =\n{fmt(A)}")

    eigenvalues, eigenvectors = np.linalg.eig(A)

    print(f"\nEigenvalues:")
    for i, val in enumerate(eigenvalues):
        if np.isreal(val):
            print(f"  lambda_{i+1} = {val.real:.6f}")
        else:
            print(f"  lambda_{i+1} = {val:.6f}")

    print(f"\nEigenvectors (columns):")
    print(fmt(eigenvectors))

    # Verify Av = lambda v for each eigenpair
    print("\nVerification (Av = lambda v):")
    for i in range(len(eigenvalues)):
        v = eigenvectors[:, i]
        lv = eigenvalues[i] * v
        av = A @ v
        err = np.linalg.norm(av - lv)
        status = "PASS" if err < 1e-10 else "FAIL"
        print(f"  [{status}] eigenpair {i+1}  (error = {err:.2e})")


def cmd_svd(args: argparse.Namespace) -> None:
    """Singular Value Decomposition: A = U Sigma V^T."""
    A = parse_matrix(args.matrix)
    section("Singular Value Decomposition (SVD)")
    print(f"\nA =\n{fmt(A)}")

    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    print(f"\nU =\n{fmt(U)}")
    print(f"\nSingular values = {fmt(s)}")
    print(f"\nV^T =\n{fmt(Vt)}")

    cond = s[0] / s[-1] if s[-1] != 0 else float("inf")
    print(f"\nCondition number = {cond:.6f}")

    Sigma = np.diag(s)
    verify("U Sigma V^T = A", U @ Sigma @ Vt, A)


def cmd_analyze(args: argparse.Namespace) -> None:
    """Full matrix analysis."""
    A = parse_matrix(args.matrix)
    section("Full Matrix Analysis")
    print(f"\nA =\n{fmt(A)}")
    m, n = A.shape

    # Basic properties
    print(f"\nShape:       {m} x {n}")
    print(f"Rank:        {np.linalg.matrix_rank(A)}")
    print(f"Trace:       {np.trace(A):.6f}")

    is_square = m == n
    if is_square:
        det = np.linalg.det(A)
        print(f"Determinant: {det:.6f}")

    # Eigenvalues
    if is_square:
        eigenvalues = np.linalg.eigvals(A)
        print(f"\nEigenvalues:")
        for i, val in enumerate(eigenvalues):
            if np.isreal(val):
                print(f"  lambda_{i+1} = {val.real:.6f}")
            else:
                print(f"  lambda_{i+1} = {val:.6f}")

    # Singular values and condition number
    s = np.linalg.svd(A, compute_uv=False)
    print(f"\nSingular values: {fmt(s)}")
    cond = s[0] / s[-1] if s[-1] != 0 else float("inf")
    print(f"Condition number: {cond:.6f}")

    # Symmetry and positive definiteness
    if is_square:
        symmetric = np.allclose(A, A.T)
        print(f"\nSymmetric:          {symmetric}")
        if symmetric:
            eigs_real = np.linalg.eigvalsh(A)
            pos_def = bool(np.all(eigs_real > 0))
            pos_semi = bool(np.all(eigs_real >= 0))
            print(f"Positive definite:  {pos_def}")
            print(f"Positive semi-def:  {pos_semi}")

    # Inverse (if square and non-singular)
    if is_square and np.linalg.matrix_rank(A) == n:
        Ainv = np.linalg.inv(A)
        print(f"\nA^(-1) =\n{fmt(Ainv)}")
        verify("A A^(-1) = I", A @ Ainv, np.eye(n))

    # Decompositions
    print("\n" + "-" * 40)
    print("  Decompositions")
    print("-" * 40)

    # QR
    Q, R = np.linalg.qr(A)
    print(f"\n[QR] Q =\n{fmt(Q)}")
    print(f"\n[QR] R =\n{fmt(R)}")

    # LU (square only)
    if is_square:
        P, L, U = la.lu(A)
        print(f"\n[LU] P =\n{fmt(P)}")
        print(f"\n[LU] L =\n{fmt(L)}")
        print(f"\n[LU] U =\n{fmt(U)}")

    # Cholesky (if symmetric positive definite)
    if is_square and symmetric and pos_def:
        Lc = np.linalg.cholesky(A)
        print(f"\n[Cholesky] L =\n{fmt(Lc)}")

    # SVD
    Usvd, ssvd, Vtsvd = np.linalg.svd(A, full_matrices=False)
    print(f"\n[SVD] U =\n{fmt(Usvd)}")
    print(f"\n[SVD] Sigma = {fmt(ssvd)}")
    print(f"\n[SVD] V^T =\n{fmt(Vtsvd)}")


def cmd_solve(args: argparse.Namespace) -> None:
    """Solve Ax = b."""
    A = parse_matrix(args.matrix)
    b = parse_vector(args.b)
    section("Solve Ax = b")
    print(f"\nA =\n{fmt(A)}")
    print(f"\nb = {fmt(b)}")

    if A.shape[0] != A.shape[1]:
        print("\n  [INFO] Non-square system — using least-squares solution.")
        x, residuals, rank, sv = np.linalg.lstsq(A, b, rcond=None)
    else:
        rank = np.linalg.matrix_rank(A)
        if rank < A.shape[1]:
            print("\n  [ERROR] Matrix is singular (rank-deficient). No unique solution.")
            sys.exit(1)
        x = np.linalg.solve(A, b)

    print(f"\nx = {fmt(x)}")

    verify("Ax = b", A @ x, b)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Linear Algebra Toolkit — matrix decompositions and analysis"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # QR
    p = subparsers.add_parser("qr", help="QR decomposition")
    p.add_argument("--matrix", required=True, help="Matrix as JSON (list of lists)")

    # LU
    p = subparsers.add_parser("lu", help="LU decomposition with pivoting")
    p.add_argument("--matrix", required=True, help="Matrix as JSON (list of lists)")

    # Cholesky
    p = subparsers.add_parser("cholesky", help="Cholesky decomposition")
    p.add_argument("--matrix", required=True, help="Matrix as JSON (list of lists)")

    # Eigen
    p = subparsers.add_parser("eigen", help="Eigenvalues and eigenvectors")
    p.add_argument("--matrix", required=True, help="Matrix as JSON (list of lists)")

    # SVD
    p = subparsers.add_parser("svd", help="Singular value decomposition")
    p.add_argument("--matrix", required=True, help="Matrix as JSON (list of lists)")

    # Analyze
    p = subparsers.add_parser("analyze", help="Full matrix analysis")
    p.add_argument("--matrix", required=True, help="Matrix as JSON (list of lists)")

    # Solve
    p = subparsers.add_parser("solve", help="Solve Ax = b")
    p.add_argument("--matrix", required=True, help="Matrix A as JSON (list of lists)")
    p.add_argument("--b", required=True, help="Vector b as JSON list")

    args = parser.parse_args()

    commands = {
        "qr": cmd_qr,
        "lu": cmd_lu,
        "cholesky": cmd_cholesky,
        "eigen": cmd_eigen,
        "svd": cmd_svd,
        "analyze": cmd_analyze,
        "solve": cmd_solve,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
