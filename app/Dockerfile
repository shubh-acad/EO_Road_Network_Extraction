#Pull base image
FROM ghcr.io/osgeo/gdal:ubuntu-full-3.10.0

# install pip
RUN apt-get update  

RUN apt-get -y install python3-pip --fix-missing

RUN apt-get -y install python3.12-venv


# Set the working directory in the container
WORKDIR /app

#Create other directories in the container

RUN mkdir /app/kml
RUN mkdir /app/source
RUN mkdir /app/tests


#Copy all necesssary files and folders

COPY source/ /app/source/
COPY kml/ /app/kml/
COPY tests/ /app/tests/
COPY pytest.ini  /app/
COPY requirements.txt /app/


#Create Python Virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Install the necessary dependencies
RUN pip install --no-cache-dir -r /app/requirements.txt