# Handwritten digits

The neural network playground uses two public collections of handwritten digits.

| File | What it holds | Comes from |
| --- | --- | --- |
| `strokes.js` | 4,000 digits as pen strokes: 3,000 by 30 people to learn from, 1,000 by 14 other people to test with | Pen-Based Recognition of Handwritten Digits |
| `net.js` | The weights of a small network that was trained beforehand | Trained on MNIST and on Pen-Based Recognition of Handwritten Digits |

**Pen-Based Recognition of Handwritten Digits** by E. Alpaydin and F. Alimoglu, 1996, UCI Machine Learning Repository, https://doi.org/10.24432/C5MG6K, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Changes: 4,000 of the 10,992 digits were picked at random, the same number of each. Points that hardly change a line were left out, and the coordinates were scaled and rounded.

**MNIST** by Y. LeCun and C. Cortes, licensed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Its images are not part of this site. They were used to train the network, together with 7,494 digits of the pen collection. The weights in `net.js` were shifted so that each neuron's ten votes add up to zero, and rounded to 8 bits.
