# Provider checks and historical benchmark

The live Open-Meteo archive returned daily records for 1991–2024 at four selected points. These are gridded historical estimates, not farm measurements. Raw responses were stored in the temporary directory farm-v2-climate outside Git. Requests used Asia/Kolkata, daily precipitation and minimum and maximum temperature. SHA-256 identifies the retrieved files.

| Location | Days | SHA-256 |
|---|---:|---|
| Jodhpur | 12419 | 0658221594789dbd0b28e6c15de722559672b6bd226ddd7ae266c70a96225443 |
| Pune | 12419 | a033a997332c1fbb79e5f82e23265d5877f09b7f522fdd60f09d9a389e2ed4aa |
| Nagpur | 12419 | 4a338a5a965bc40e9a66bd13216858ac6a0a2ef23ceaaf0c16617a559d102e04 |
| Coimbatore | 12419 | 019908c66ed6e4fb6353e041a205e11284b9ff9652f32d3ef388b8187e7ae647 |

Each method uses the same 16 region-year targets in 2021–2024. Rolling predictions use preceding years only. RMSE in mm/year was 289.58 for 3 years, 291.35 for 5 years, 318.39 for 10 years, 391.85 for 30 years and 506.58 for the pooled 30-year mean. The pooled mean combines regions without adjustment. These dependent region-years do not establish a general ranking. Current-vintage reanalysis may differ from the information historically available.

NOAA PSL Niño 3.4 returned 1,884 monthly rows. A content-addressed cache replay matched the downloaded values. SHA-256 2f2e5d3bdb0b3cc76a3172d8213b254fd7522923e7adc05d572fbcd46cb110be. The index is a current retrospective vintage. Its historical publication times were not established.

Sources include [Open-Meteo historical weather](https://open-meteo.com/en/docs/historical-weather-api), [NASA POWER daily API](https://power.larc.nasa.gov/docs/services/api/temporal/daily/), [NOAA Niño 3.4](https://psl.noaa.gov/data/timeseries/month/Nino34/), [NOAA climate indices](https://psl.noaa.gov/data/timeseries/month/), and [IMD data supply](https://mausam.imd.gov.in/thiruvananthapuram/Datasupply.php). IMD access can require payment. No purchase was made. ERA5 and Copernicus credentials and permissions were not tested. AGMARKNET and IMD remain unconfigured. Licensing and attribution must be checked for each intended reuse.
