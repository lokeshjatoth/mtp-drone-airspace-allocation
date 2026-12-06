# MTP: Dynamic Multi-Lane 3D Airspace Allocation for Energy-Efficient Drone-Based Last-Mile Delivery with Multicontroller Handover

Data collection, cleaning and simulation-ready inputs for the MTP (IPG-MBA, ABV-IIITM Gwalior).

Run order: `sh scripts/00_download_raw.sh`, then scripts 01 to 06 in `scripts/` (pandas, numpy, matplotlib).

Sources: CMU quadcopter and VTOL drone flight data (CC BY 4.0, doi 10.1184/R1/12683453.v1 and 10.1184/R1/21997787.v3), Delhivery trip data (Kaggle nayanack/delhivery, raw file not included), OpenFlights airports.

Folders: `data/clean`, `data/simulation`, `scripts`, `figures`, `report`.

Limits: hubs, sectors and city no-fly zones are synthetic. Energy model is fitted on short light-load quadcopter flights and extrapolated. 5 km airport buffer is an assumption. No simulation results yet.
