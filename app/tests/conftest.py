# -*- coding: utf-8 -*-
"""
@author: shubh
"""
import pytest

#Define a pytest_addoption function to allow commandline arguments
def pytest_addoption(parser):
        parser.addoption("--lat",type=float, default=37.77,
                         help="Latitude of place")
        parser.addoption("--long",type=float, default=-122.41,
                         help="Longitude of place")
        parser.addoption("--distance",type=float, default=5000,
                         help="Buffer distance in metres")
        parser.addoption("--out_dir",type=str, default="/app/results",
                         help="Output directory to store input image and results ")
        
        
#Define fixtures for pytest
@pytest.fixture
def lat(request):
    return request.config.getoption("--lat")

@pytest.fixture
def long(request):
    return request.config.getoption("--long")


@pytest.fixture
def distance(request):
    return request.config.getoption("--distance")

@pytest.fixture
def out_dir(request):
    return request.config.getoption("--out_dir")