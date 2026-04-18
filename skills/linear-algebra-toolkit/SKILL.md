---
name: linear-algebra-toolkit
description: Linear algebra computations — QR, LU, Cholesky decomposition, eigenvalues/eigenvectors, SVD, positive definiteness check, determinant, matrix inverse, condition number. Based on Green Book Ch.3.6. Use when user needs matrix decompositions or linear algebra operations.
---

# Linear Algebra Toolkit

## Overview
Computational tool for linear algebra operations commonly tested in quant interviews and used in quantitative finance (portfolio optimization, PCA, covariance matrix analysis).

## Prerequisites
- Python 3.8+ with `numpy`, `scipy`

## Usage

```bash
# QR decomposition
python3 ~/.claude/skills/linear-algebra-toolkit/scripts/linalg_toolkit.py qr --matrix '[[1,2],[3,4]]'

# LU decomposition
python3 ~/.claude/skills/linear-algebra-toolkit/scripts/linalg_toolkit.py lu --matrix '[[2,1,1],[4,3,3],[8,7,9]]'

# Cholesky decomposition
python3 ~/.claude/skills/linear-algebra-toolkit/scripts/linalg_toolkit.py cholesky --matrix '[[4,2],[2,3]]'

# Eigenvalues and eigenvectors
python3 ~/.claude/skills/linear-algebra-toolkit/scripts/linalg_toolkit.py eigen --matrix '[[4,-2],[1,1]]'

# SVD
python3 ~/.claude/skills/linear-algebra-toolkit/scripts/linalg_toolkit.py svd --matrix '[[1,2],[3,4],[5,6]]'

# Full analysis (all decompositions + properties)
python3 ~/.claude/skills/linear-algebra-toolkit/scripts/linalg_toolkit.py analyze --matrix '[[4,2,1],[2,5,3],[1,3,6]]'

# Solve linear system Ax = b
python3 ~/.claude/skills/linear-algebra-toolkit/scripts/linalg_toolkit.py solve --matrix '[[2,1],[5,3]]' --b '[4,7]'
```

## Key Concepts
- **QR**: A = QR where Q orthogonal, R upper triangular
- **LU**: PA = LU where L lower triangular, U upper triangular
- **Cholesky**: A = LL^T for positive definite A
- **Eigenvalue**: Av = λv, det(A-λI) = 0
- **SVD**: A = UΣV^T
- **Positive definite**: All eigenvalues > 0, all leading minors > 0
