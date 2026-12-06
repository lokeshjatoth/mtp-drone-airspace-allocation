#!/bin/sh
# Downloads the raw source files into data/raw (not stored in this repo).
mkdir -p data/raw && cd data/raw
curl -L -o m100_parameters.csv https://ndownloader.figshare.com/files/26385034      # CMU quadcopter, CC BY 4.0, doi 10.1184/R1/12683453.v1
curl -L -o m100_flights.csv    https://ndownloader.figshare.com/files/26385151
curl -L -o vtol_parameters.csv https://ndownloader.figshare.com/files/42619648      # CMU VTOL, CC BY 4.0, doi 10.1184/R1/21997787.v3
curl -L -o delhivery.csv https://github.com/Ratnesh-181998/Delhivery-Logistics-Analysis-Dashboard/raw/main/delhivery_data.csv  # mirror of Kaggle nayanack/delhivery
curl -L -o airports.dat https://raw.githubusercontent.com/jpatokal/openflights/master/data/airports.dat   # OpenFlights
