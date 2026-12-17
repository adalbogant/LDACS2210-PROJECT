# METABRIC Visualisation Dashboard
LDACS2210 - Information Visualisation project
Authors: GARLEMENT Louis (NOMA: 84642600) & RENCELOT Maëlle (NOMA: 47152300)
Last modification: December 17, 2026

## Software presentation
This software was designed to help explore the METABRIC dataset, containing information about breast cancer patients. The dataset contains 31 clinical attributes, 489 mRNA z-score values and 173 indications of gene mutations.

For more information about the software and its capabilities, please refer to the report file (.pdf).

## Installation
After downloading the software's files, download the dataset and place the CSV in a folder named `data` at the root of the project, with the name `METABRIC.csv`. 
To install the required packages, please run `pip install -r requirements.txt`

If you want to precompute a few files for quicker computation later on, you can run the python file `python -m preprocessing.load_data` located in the `preprocessing` folder. This will compute the dataset with imputed values as well as compute the PCA on mRNA z-scores and the t-SNE reduction for those as well with perplexity 5.0, 10.0, 20.0, 30.0, 40.0 and 50.0. This is not mandatory (it would be done automatically otherwise), but it speeds up the computation, especially for t-SNE.

To launch the app once the requirements are installed and the dataset is inserted in the files, run `python app.py`.

## User guide
A user guide is available directly in the app, by clicking on the `ⓘ` button in the top right corner.