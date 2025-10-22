# EO Road Network Extraction
This application extracts the road network for a particular area,the coordinates of which are enetered by the user and the buffer distance to be entered by the user.
NOTE : AWS credentials are required to download the data.


## Directory Structure
This section clearly mentions the directory structure utilised to run this  project.

![Initial Directory Structure](pics/directory_0.png "Initial Directory Structure")


+The main directory is named as **app**. 

+This directory contains **Dockerfile** needed to build docker.\
It also contains ***requirements.txt*** file that contains list of packages required to run the solution script inside docker.

+The source code to run the project is located in **source** directory and the script is named as ***solution.py***.This scipt contains the main code. \
+The **kml** directory contains the ***WRS-2_bound_world_0.kml*** file which has the polygons for all footprints of Landsat scenes and contains the WRS path row identifiers for each landsat scene.This file is available at[Link](https://www.usgs.gov/media/files/landsat-wrs-2-scene-boundaries-kml-file).

+The **tests** directory contains :
+   ***conftest.py*** script that contains pytest addoptions and fixtures to allow commandline arguments while using pytest
+   ***test_solution.py*** script is used to run tests.
+   **test_input** directory that contains ***demo.TIF*** raster image to run the tests on an image file.







## Deployment

Deployment section discusses in detail the deployment.One assumption is made here that the system has already the **docker engine** installed on the system.Here,the host system was **Windows** hence, **Docker Desktop** was used to install docker on the system.

### Building the docker

1.First go inside **app** directory on the terminal/cmd prompt (by doing **cd** ) having all the directories mentioned above.

```bash
docker buildx build -t finalcheck . --no-cache
```
Here,the name of docker image is taken as **finalcheck** 

The prompt will look like this :

![Docker build_1](pics/build_one.png "Docker Build in progress")
![Docker build_2](pics/build_two.png)

2.In order to download the files from **AWS**, we need credentials as signed requests need to go to aws landsat bucket which is a request payer bucket.
Now,run the docker by mapping the directory where **.aws** directory is present. Make sure the **configure** and ** credentials** file are present in the host system.

```bash
docker run -v C:/Users/shubh/.aws:/root/.aws  -it finalcheck
```
Here, I have mapped credentials to **root** folder of the docker system.
Make sure the aws credentials are **valid**.

3.Now,the docker is running and we will have the results like this :

![Inside docker](pics/docker_1.png "Inside docker")

After we have run the command,a container is spun up on docker image **finalcheck**.

4.The directory structure inside docker looks like this :

![Inside docker](pics/tree_1.png "Directory structure inside docker")


5. Here,the container id is **998d91f856b7** as shown in the image and we are currently inside **app** directory.
Now,we run our python script using the following command.

```bash
python source/solution.py --lat 37.77 --long -122.41 --distance 5000 --out_dir results
```
The cli arguments are as follows : \
+ **--lat** specifies the latitude of the place i.e.37.77 for San Francisco
+ **--long** specifies the longitude of the place i.e. -122.41 for San Francisco
+ **--distance** specifies the buffer distance in metres from the latitude longitude within which we have to find the road network.
+ **--out_dir** specifies the output directory which we have declared here as **results**, which means the results will be created inside the **app** directory.

**NOTE** : Point to be noted here,when this script runs it automatically searches for the **latest** landsat image of that area,downloads bands 2,3,4 i.e. Blue,green and red respectively and generates outputs on them.

Once, we run this command, the script will run inside docker and we can see the results inside results folder, directory with a timestamp is generated i.e.**2025-08-29_16-22-59** which contains the **input** folder and **output** folder.

The prompt looks like this :

![terminal results](pics/results_1.png "terminal results")


Clearly, it can be seen the three files have been downloaded in input directory and outputs have been generated.

![directory structure post generation of results](pics/tree_2.png "Directory structure post generation of results")



## Results-Validation

We can see our results by copying our results into local file system by running this command,as we know our docker container name as **998d91f856b7** and we create **results** in our local file system,the path inside our local file system is **E:/results**:

```bash
  docker cp 998:/app/results/. results/
```
The files are successfully copied into local file system. We can validate them now.

1. The results are downloaded in a results directory with a directory having a timestamp which denotes the run.


![Local file system results](pics/results_download.png "Local file system results")

2.The **tci.jpg** is available in output directory.

![True color file](pics/tci.jpg "True color Image")


3. The **map.jpg** file is available in output directory.

![Map file](pics/map.jpg "Map Image")

## Testing-Running Tests

1.To run tests,we have created a tests folder having two scripts known as **test_solution.py** and **conftest.py**

From the **app** directory which is our parent directory,we type and run this command on our docker container.

```bash
  pytest tests/test_solution.py --lat 37.77 --long -122.41 --distance 5000 --out_dir tests/results -s
```
The cli arguments are same as mentioned in **Deployment** section.This test script will :
+   Run assertions using the **demo.TIF** file available in **tests/test_input** directory and check whether the functions are working correctly or not.
+   Run main function with all cli parameters and check whether all files are getting downloaded or not inside **input** directory and output is getting generated in **output** directory or not.
+   **-s** tag **(can be added)**  to print all the print statements inside the test_solution script.

![Test results](pics/pytest_results.png "Test results")


2. The directory structure looks like this now :


![Directory structure after running tests](pics/test_directory_structure.png "Directory structure after running tests")


3.The tests logs are created at **/app/tests/logs/** in a logfile called ***test_runs.log*** file.
## Support

Further,**pics** directory is added to display snapshots
and **results** directory has been added to store results.
Also,**cache** folder is created by the system and can be deleted.

For support, email Shubham Sharma at shubham.thb@gmail.com.

