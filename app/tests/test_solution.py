# -*- coding: utf-8 -*-
"""
Created on Thu Aug 28 12:41:03 2025

@author: shubh
"""

import pytest
import numpy as np
import rasterio as rio
import os
import sys

#Set system path to the parent directory where all our code exists
sys.path.insert(0,r'/app')

from source import solution

#Demo file static path available at tests/test_input
fpath=r'/app/tests/test_input/demo.TIF'


#Tests open file function and checks whether it returns a numpy array or not
def test_open_file():
    
    assert isinstance(solution.open_file(fpath),np.ndarray),"Should be a Numpy Array"

#Tests whether normalised image function's output is within the range 0-255
def test_normalise_image():
    with rio.open(fpath) as fp:
        band=fp.read(1)

    norm=solution.normalise_image(band)
    assert np.ptp(norm)==255,"Image is correctly scaled betweeb 0 to 255"
    

#Tests main function
def test_main(lat,long,distance,out_dir):
    
    #All parameters such as latitude,longitude,distance and output direcory
    #satisfy the constraints or not
    assert -90.0 < lat < 90.0,"Latitude should be within -90 to 90"
    assert -180.0 <long< 180.0,"Longitude should be within -180 to 180"
    assert isinstance(out_dir,str),"Should be a string"
    assert isinstance(distance,float),"Should be an integer"
    
    #Class defined to pass these parameters as single object to main function
    class inpt():
        
        def __init__(self, lat,long,distance,out_dir):
                
            self.lat = lat
            self.long =long
            self.distance=distance
            self.out_dir=out_dir
    
    #Initialise an object of inpt class        
    testinput=inpt(lat,long,distance,out_dir)
    
    #Call main function and run it
    wkdir=solution.main(testinput) 
    
    #Test whether all 3 files were downloaded or not
    titlist=[file[-6:] for file in os.listdir(os.path.join(wkdir,'input'))]
    assert set(['B2.TIF','B3.TIF','B4.TIF'])==set(titlist),"All input files not present"
    
    #Test whether all outputs are generated or not
    outlist=[file[-7:] for file in os.listdir(os.path.join(wkdir,'output'))]
    assert set(['tci.jpg','map.jpg'])==set(outlist),"All output files not generated"
        
    #Logs generated at a location
    print("Tests log stored at :{}".format('/app/tests/logs/test_runs.log'))            
  
    