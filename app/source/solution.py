# -*- coding: utf-8 -*-
"""
@author: shubh
"""

# Import all packages
import os
import numpy as np
import matplotlib.pyplot as plt
import osmnx as ox
from PIL import Image
import rasterio as rio
import boto3
import argparse
import geopandas as gpd
from shapely.geometry import Point
from datetime import datetime
from collections import OrderedDict
import sys

#Set system path to the parent directory where all our code exists
sys.path.insert(0,r'/app')


#Function that accepts file path,opens it and returns an array
def open_file(file):
    with rio.open(file) as src:
        band=src.read(1)
    return band

#Function that takes input an array and normalises it in the range 0-255 i.e. 8 bit
def normalise_image(image):
    
    image=(image-image.min())/(image.max()-image.min())
    image=(image*255).astype('uint8')
    return image

# main function accepts cli arguments and processes them
def main(inpt):
    
    #Check for output directory if it exists otherwise create it
    if not(os.path.exists(inpt.out_dir)):
        os.mkdir(inpt.out_dir)
    
    #takes current timestamp and create a directory inside in which results are stored
    timestamp=datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    inpt.out_dir=os.path.join(inpt.out_dir,timestamp)
    print("\n The Output Directory has been modified and exists at : {}".format(inpt.out_dir))
    os.mkdir(inpt.out_dir)
    wkdir=inpt.out_dir
        
    #Create input and output directories inside the directory where results are stored
    inp_dir=os.path.join(wkdir,'input')
    out_dir=os.path.join(wkdir,'output')
    os.mkdir(inp_dir)
    os.mkdir(out_dir)
    
    #Get kml path to fetch the WRS path & row crucial to find path to aws bucket
    kml_path=os.path.join("kml/WRS-2_bound_world_0.kml")
    print("\nKML Path:{}".format(kml_path))
    
    #Read kml file as geopandas dataframe
    gdf=gpd.read_file(kml_path)
    
    #For San Francisco
    #lon=-122.41
    #lat=37.77
    
    #Display entered inputs to user
    print("\nEntered Latitude is : {}".format(inpt.lat))
    print("\nEntered Longitude is : {}".format(inpt.long))
    print("\nEntered Buffer distance in meters is :{}".format(inpt.distance))
    print("\nEntered Output Directory is :{}".format(inpt.out_dir))
    
    #create point object to query the dataframe
    test_point=Point(inpt.long,inpt.lat)
    
    #query dataframe to fetch polygon containing that point
    polygon= gdf[gdf.geometry.contains(test_point)]
    #Fetch Name of that polygon which is identifier of WRS path and row
    if len(polygon)==0:
        print("\nNo matching WRS path and row found!!!! Try Changing the lat. long. ")
        print("\nSystem Exiting!!!!   Retry with new lat. long.")
        sys.exit(1)
        
    wrs=polygon.iloc[0]['Name'].split('_')
    #Create a list of both path and row
    wrs=['0'+i if len(i)<3 else i  for i in wrs]
    
    
    #Get aws bucket id and set other aws parameters
    bucket = 'usgs-landsat'
    #Generate prefix according to wrs path and row
    prefix = 'collection02/level-2/standard/oli-tirs/2025/'+wrs[0]+'/'+wrs[1]+'/' 
    
    #Create boto3 client object
    client = boto3.client('s3')
    #get list of all scenes
    result = client.list_objects(Bucket=bucket, Prefix=prefix, Delimiter='/',RequestPayer='requester')
    
    #get list of all Landsat-8 scenes
    folder_list=[folders.get('Prefix').split('/')[-2] for folders in result.get('CommonPrefixes') if 'LC08' in folders.get('Prefix').split('/')[-2]]
    
    #Create dictionary with date_time of acquisitions as keys and scene identifier as values
    date_dict={datetime.strptime(i.split('_')[3],"%Y%m%d"):i for i in folder_list}
    #sort dictionary to get latest scene
    sorted_dict = OrderedDict(sorted(date_dict.items()))
    #fetch latest scene identifier
    fin_id=list(sorted_dict.items())[-1][1]
    
    
    #Fetch all bands of the scene in a list
    result_files = client.list_objects(Bucket=bucket, Prefix=prefix+fin_id+'/', Delimiter='/',RequestPayer='requester')
    
    #Fetch only Band 2-Blue, Band 3-Green, Band 4-Red from the lists
    file_list=[files['Key'] for files in result_files.get('Contents') if ('B2' in files['Key']) or ('B3' in files['Key']) or ('B4' in files['Key'])]
    
    
    #Download all files in a input folder of output directory given by user
    for i in file_list:
        ident=i.split('/')[-1]
        print("\nDownload started for file {} i.e. Band : {}".format(ident,ident[-5]))
        client.download_file(Bucket=bucket,Key=i,Filename=os.path.join(inp_dir,ident),ExtraArgs={'RequestPayer': 'requester'})
        print("\nFile :{} download complete".format(ident))
    
    #open all files as arrays
    for files in os.listdir(inp_dir):
        #print(files)
        if 'B2' in files:
            blue=open_file(os.path.join(inp_dir,files))   #Blue band
        if 'B3' in files:
            green=open_file(os.path.join(inp_dir,files))
        if 'B4' in files:
            red=open_file(os.path.join(inp_dir,files))
    
    #Normalise each band to 0-255 and uint8
    norm_blue=normalise_image(blue)
    norm_green=normalise_image(green)
    norm_red=normalise_image(red)
    
    #Generate a stack of three bands as rgb
    rgb_stack=np.dstack([norm_red,norm_green,norm_blue])
    
    #Convert array to PIL image object and save it to jpg 
    im=Image.fromarray(rgb_stack)
    im.save(os.path.join(out_dir,"tci.jpg"))
    print("\nTrue Color Image Generated successfully at : {}".format(os.path.join(out_dir,"tci.jpg")))
    
    #Create a query point for fetching road network from osm
    point = (test_point.y,test_point.x)
    
    #The buffer distance from that point to fetch road network within
    buffer_distance = inpt.distance
    
    #Fetch the road network graph   
    G = ox.graph_from_point(point, dist=buffer_distance, network_type='all')
    #network_type can be set to 'drive' for driveable roads also
   
    #generate geodataframe from Graph for edges and nodes
    nodes,edges=ox.graph_to_gdfs(G)
    
    
    #Make crs same for nodes and edges 
    with rio.open(os.path.join(inp_dir,files)) as src:
        
        edges=edges.to_crs(src.crs)
        nodes=nodes.to_crs(src.crs)
    
    #Generating plots and setting extent as same of parent image
    fig,ax=plt.subplots()
    ax.imshow(rgb_stack,cmap='gray',extent=(src.bounds.left,src.bounds.right,src.bounds.bottom,src.bounds.top),aspect='auto')
    
    #make axis off
    ax.axis('off')
    
    #setting the limit of the plot to only within the graph bounds
    ax.set_xlim(nodes.total_bounds[0],nodes.total_bounds[2])
    ax.set_ylim(nodes.total_bounds[1],nodes.total_bounds[3])
        
   
    
    #Plot edges on plot
    edges.plot(ax=ax,color='yellow',linewidth=0.2)
    
    #save final plot as map image
    fig.savefig(os.path.join(out_dir,'map.jpg'),dpi=300, bbox_inches='tight',pad_inches = 0)
    print("\nMap Image Generated successfully at {}".format(os.path.join(out_dir,'map.jpg')))
    
    #return final working directory(only useful in running tests)
    return wkdir

    
if __name__ == "__main__":
    
    #fetch latitude,longitude,buffer distance and output directory from user as command line argument
    #Default values have been set for San Francisco
    parser = argparse.ArgumentParser()
    parser.add_argument('-la','--lat', type=float, default=37.77, help='latitude of place')
    parser.add_argument('-lo','--long', type=float, default=-122.41, help='longitude of place')
    parser.add_argument('-d','--distance', type=int, default=5000, help='buffer distance in meters')
    parser.add_argument('-od','--out_dir', type=str, default='/app/results', help='Output directory to store results')
    inpt= parser.parse_args()
    main(inpt)
    