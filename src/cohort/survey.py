"""Survey-weighted means and linear regression with design-based standard errors.

Standard errors use Taylor linearization with strata and sampling units (PSUs),
the method NCHS uses. Everyone who was examined stays in the design, and the study
group is passed as ``domain``: people outside it add nothing to the estimate, but
their strata and PSUs still count towards its uncertainty.

This is written out here because samplics, the survey package used to check it, is
archived and its regression has no ``domain`` option.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats

STRATUM = "stratum"
PSU = "psu"
WEIGHT = "weight"


@dataclass(frozen=True)
class Fit:
    """Coefficients of a weighted linear model and their design-based covariance."""

    coef: pd.Series
    cov: pd.DataFrame
    df: int
    n: int

    def combine(self, multipliers: pd.Series) -> dict[str, float]:
        """Estimate a weighted sum of coefficients, with a 95% interval and p-value."""
        m = multipliers.reindex(self.coef.index, fill_value=0.0).to_numpy(dtype=float)
        estimate = float(m @ self.coef.to_numpy())
        se = float(np.sqrt(m @ self.cov.to_numpy() @ m))
        margin = float(stats.t.ppf(0.975, self.df)) * se
        return {
            "estimate": estimate,
            "se": se,
            "low": estimate - margin,
            "high": estimate + margin,
            "p": float(2 * stats.t.sf(abs(estimate) / se, self.df)),
            "n": self.n,
        }

    def term(self, name: str) -> dict[str, float]:
        """Estimate one coefficient."""
        return self.combine(pd.Series({name: 1.0}))


def fit_linear(design: pd.DataFrame, y: pd.Series, x: pd.DataFrame, domain: pd.Series) -> Fit:
    """Fit a weighted linear model of ``y`` on ``x`` within ``domain``.

    ``design`` holds stratum, psu and weight for everyone who was examined. ``x`` must
    include its own intercept. All inputs share one index. Degrees of freedom are the
    number of PSUs minus the number of strata.
    """
    inside = domain.astype(bool).to_numpy()
    if not (design.index.equals(y.index) and design.index.equals(x.index)):
        raise ValueError("design, y and x must share one index")
    if y[inside].isna().any() or x[inside].isna().any(axis=None):
        raise ValueError("missing values inside the domain; exclude them from the domain instead")
    if (design[WEIGHT] <= 0).any():
        raise ValueError("weights must be positive; keep only people who were examined")

    xi = x[inside].to_numpy(dtype=float)
    yi = y[inside].to_numpy(dtype=float)
    wi = design.loc[inside, WEIGHT].to_numpy(dtype=float)
    if np.linalg.matrix_rank(xi) < xi.shape[1]:
        raise ValueError("x has redundant columns inside the domain")
    bread = np.linalg.inv(xi.T @ (wi[:, None] * xi))
    beta = bread @ (xi.T @ (wi * yi))

    scores = np.zeros((len(design), xi.shape[1]))
    scores[inside] = (wi * (yi - xi @ beta))[:, None] * xi
    totals = (
        pd.DataFrame(scores).groupby([design[STRATUM].to_numpy(), design[PSU].to_numpy()]).sum()
    )
    meat = np.zeros((xi.shape[1], xi.shape[1]))
    strata = totals.groupby(level=0)
    for stratum, group in strata:
        if len(group) < 2:
            raise ValueError(f"stratum {stratum} has a single PSU")
        centered = (group - group.mean()).to_numpy()
        meat += len(group) / (len(group) - 1) * centered.T @ centered

    return Fit(
        coef=pd.Series(beta, index=x.columns),
        cov=pd.DataFrame(bread @ meat @ bread, index=x.columns, columns=x.columns),
        df=len(totals) - strata.ngroups,
        n=int(inside.sum()),
    )


def mean(design: pd.DataFrame, y: pd.Series, domain: pd.Series) -> dict[str, float]:
    """Weighted mean of ``y`` within ``domain``. For a yes/no column this is a share."""
    intercept = pd.DataFrame({"mean": 1.0}, index=design.index)
    return fit_linear(design, y, intercept, domain & y.notna()).term("mean")


def dummies(column: pd.Series, reference: str) -> pd.DataFrame:
    """Turn categories into 0/1 columns, leaving out the reference. Missing stays missing."""
    levels = [level for level in sorted(column.dropna().unique()) if level != reference]
    if reference not in set(column.dropna()):
        raise ValueError(f"{column.name}: reference {reference!r} not found")
    return pd.DataFrame(
        {f"{column.name}={v}": (column == v).astype(float).where(column.notna()) for v in levels},
        index=column.index,
    )
