from pathlib import Path
from PIL import Image
import numpy as np
import matplotlib.pyplot as plt

def splitThreshold(gray):
    MAX_PASSES = 50
    SETTLED = 0.5

    threshold = float(gray.mean())

    for step in range(MAX_PASSES):
        darkPixels = gray[gray <= threshold]
        brightPixels = gray[gray > threshold]

        if darkPixels.size == 0 or brightPixels.size == 0:
            break

        movedThreshold = (darkPixels.mean() + brightPixels.mean()) / 2.0
        hasSettled = abs(movedThreshold - threshold) < SETTLED
        threshold = movedThreshold

        if hasSettled:
            break

    return int(round(threshold))

def erode(mask):
    erodedMask = mask.copy()

    for rowShift in (-1, 0, 1):
        for colShift in (-1, 0, 1):
            erodedMask &= np.roll(np.roll(mask, rowShift, axis = 0), colShift, axis = 1)

    return erodedMask

def rotateMask(mask, angle):
    maskImage = Image.fromarray((mask * 255).astype(np.uint8))
    turnedMask = maskImage.rotate(angle, resample = Image.NEAREST, expand = True, fillcolor = 0)
    return np.asarray(turnedMask) > 127

def boundingBox(mask):
    rows, cols = np.nonzero(mask)
    return rows.min(), rows.max(), cols.min(), cols.max()

def boxArea(mask, angle):
    top, bottom, left, right = boundingBox(rotateMask(mask, angle))
    return (bottom - top + 1) * (right - left + 1)

def findRotation(mask):
    COARSE_STEP = 1.0
    FINE_RADIUS = 1.0
    FINE_STEP = 0.1

    # A rectangle looks the same every 90 degrees, so the sweep stops there.
    coarseAngles = np.arange(0.0, 90.0, COARSE_STEP)
    bestAngle = min(coarseAngles, key = lambda angle: boxArea(mask, angle))

    fineAngles = np.arange(bestAngle - FINE_RADIUS, bestAngle + FINE_RADIUS + FINE_STEP / 2, FINE_STEP)
    bestAngle = min(fineAngles, key = lambda angle: boxArea(mask, angle))

    # The sweep squares the card up but cannot tell portrait from landscape,
    # so add the missing quarter turn if the card is lying on its side.
    top, bottom, left, right = boundingBox(rotateMask(mask, bestAngle))

    if (right - left) > (bottom - top):
        bestAngle += 90.0

    return float(bestAngle)

imagePath = input("Enter the image filename: ")
imageFile = Path(imagePath)

if imageFile.is_file():
    image = np.asarray(Image.open(imageFile).convert("L"))

    # Isolated bright specks in the background would ruin the bounding box,
    # so the mask is eroded before the card is measured.
    cardMask = erode(image > splitThreshold(image))
    angle = findRotation(cardMask)

    rotatedImage = np.asarray(Image.fromarray(image).rotate(angle, resample = Image.BILINEAR, expand = True, fillcolor = 0))
    rotatedMask = rotateMask(cardMask, angle)

    top, bottom, left, right = boundingBox(rotatedMask)
    result = rotatedImage[top:bottom + 1, left:right + 1]

    fig, axes = plt.subplots(1, 2, figsize = (11, 5))
    axes[0].imshow(image, cmap = "gray", vmin = 0, vmax = 255)
    axes[0].set_title("Input")
    axes[0].axis("off")
    axes[1].imshow(result, cmap = "gray", vmin = 0, vmax = 255)
    axes[1].set_title("Output - aligned and cropped")
    axes[1].axis("off")
    fig.suptitle(f"{imageFile.name}  (rotated {angle:.1f} degrees)")
    fig.tight_layout()

    print(f"Image: {imageFile.name}, Rotation: {angle:.1f} degrees, Size: {result.shape[1]} x {result.shape[0]}, Aspect: {result.shape[0] / result.shape[1]:.2f}")

    plt.show()

else:
    print("The provided path is not a file.")
