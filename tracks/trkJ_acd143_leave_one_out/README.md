# Maine leave one member out ensembles on the AcadianGY 14.3 basis

driver_loo.py is the 7 December 14.3 driver (variant R3, 2006 start) with one added line that appends a leave one member out ensemble for every member. Base rows reproduce R3 exactly (maximum absolute MPI difference 0.0), and the run used the row shuffle option. The engine slot is still labeled acd141 in the scorer; in this variant it holds AcadianGY 14.3.

Result: Maine ensemble 76.05 (73.23 to 78.56). Without FVS it is 69.64 (66.81 to 72.24), below OSM at 76.04 (73.19 to 78.59), so the statement that the ensemble falls below its best member without default FVS holds on the 14.3 basis. Without CEM it is 79.23 and without the Gompertz CBM 79.13. Aggregates only.
