# ECE 4367 Project 2: De-rotate and Crop a Playing Card

Takes a photograph of a single playing card lying at an angle and returns it
squared up and cropped to its edges.

## The idea

The card is separated from the background by an automatic threshold, found by
repeatedly splitting the histogram and averaging the means of the two halves
until the value settles. The mask is then eroded once, because a single bright
speck in the background would otherwise stretch the bounding box.

The rotation angle is found by searching for it rather than by measuring edges.
The mask is rotated through a range of angles and the area of its axis aligned
bounding box is measured at each one. That area is at its smallest when the card
is square to the axes, so the angle that minimises it is the angle to undo. A one
degree sweep locates it and a tenth of a degree sweep refines it. The sweep stops
at 90 degrees because a rectangle repeats every quarter turn, and a final quarter
turn is added if the card came out lying on its side.

Searching for the minimum area box beat both PCA on the mask and corner
detection, which were the other two approaches tried.

## Running it

    python code/Hora_Lavneet_P2.py

It asks for an image filename, then shows the input beside the aligned and
cropped result and prints the rotation angle and the output size.

The test images are course material and are not included here.

Requires numpy, pillow and matplotlib.
