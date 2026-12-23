# Sample tables

The PCA and decision tree playgrounds use these small public tables. `samples.js` holds them as CSV.

| Table | What it holds | Source | License |
| --- | --- | --- | --- |
| `iris` | 150 iris flowers, four measurements in centimeters | R. A. Fisher, 1936, measured by Edgar Anderson, in the version that ships with R | Facts, freely available |
| `penguins` | 344 penguins from three islands in Antarctica, some with missing values | [palmerpenguins](https://allisonhorst.github.io/palmerpenguins/) by A. M. Horst, A. P. Hill and K. B. Gorman, 2020. Data by K. B. Gorman and the Palmer Station LTER | CC0 |
| `titanic` | Class, sex, age and survival of the 2,201 people on board, as counts | R. J. M. Dawson, 1995, "The 'Unusual Episode' Data Revisited", in the version that ships with R | Facts, freely available |
| `cars` | Fuel economy of 398 cars from 1970 to 1982, some with missing values | [Auto MPG](https://doi.org/10.24432/C5859H) by R. Quinlan, UCI Machine Learning Repository | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `tennis` | 14 days of weather, and whether somebody played | J. R. Quinlan, 1986, "Induction of Decision Trees" | Facts, freely available |

Changes: columns were given readable names, `penguins` lost its year, `cars` lost its model names, origins 1 to 3 became USA, Europe and Japan, and model years got their century.
