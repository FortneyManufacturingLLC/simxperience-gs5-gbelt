# SPDX-License-Identifier: GPL-3.0-only
"""Shared, session-scoped geometry fixtures (full CAD builds are the slow part)."""
from __future__ import annotations

import pytest

from simxperience_gs5_gbelt.fit import check_gs5_gbelt
from simxperience_gs5_gbelt.model import build_instances, build_unique_parts
from simxperience_gs5_gbelt.params import GBELT, GS5


@pytest.fixture(scope="session")
def gs5_instances():
    return build_instances(GS5, GBELT, assembly="gs5")


@pytest.fixture(scope="session")
def gbelt_instances():
    return build_instances(GS5, GBELT, assembly="gbelt", include_belts=True)


@pytest.fixture(scope="session")
def combined_instances():
    return build_instances(GS5, GBELT, assembly="combined", include_belts=True)


@pytest.fixture(scope="session")
def fit_report(combined_instances):
    return check_gs5_gbelt(GS5, GBELT, instances=combined_instances)


@pytest.fixture(scope="session")
def unique_parts():
    return build_unique_parts()
