# favorite-longshot-bias
Testing the favorite-longshot bias in 20 years of soccer betting odds

## Getting the data

Data comes from [football-data.co.uk](https://www.football-data.co.uk).
It isn't stored in this repo. To download it (about 4 minutes):

    python src/download.py

This saves 210 CSV files (10 leagues × 21 seasons, 2005/06–2025/26) to `data/raw/`.