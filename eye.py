```python
# Import required libraries
import pygame  # Used to create the animation window
import cv2     # Used to read and process the video
import numpy as np  # Used for working with arrays and numbers


# Video file name
VIDEO = "eye.mp4"

# Number of characters in one row
COLS = 110

# Size of ASCII characters
FONT_SIZE = 11

# Background colour (RGB format)
BG = (5, 5, 20)

# Colour of ASCII characters
INK = (240, 220, 205)

# Time taken to show the complete animation (in seconds)
INTRO = 5.0

# Characters used to create the ASCII image
# Different characters represent different brightness levels
RAMP = " .:-=+*#%@"

# Used to hide sudden black frames in the video
HIDE_BLACKOUTS = True


# Function to find the area containing visible content in the video
def find_box(path):

    # Open the video file
    cap = cv2.VideoCapture(path)

    # Set initial values for finding the video boundaries
    y0 = x0 = 10**9
    y1 = x1 = 0

    # Frame counter
    n = 0

    while True:

        # Read the next frame from the video
        ok, f = cap.read()

        # Stop when no more frames are available
        if not ok:
            break

        # Process every 20th frame to find visible content
        if n % 20 == 0:

            # Convert the frame into grayscale
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)

            # Find pixels having brightness greater than 12
            ys, xs = np.where(g > 12)

            # Check whether visible pixels exist
            if len(ys):

                # Find the top and bottom boundaries
                y0, y1 = min(y0, ys.min()), max(y1, ys.max())

                # Find the left and right boundaries
                x0, x1 = min(x0, xs.min()), max(x1, xs.max())

        # Increase frame counter
        n += 1

    # Return the boundaries of the visible area
    return y0, y1 + 1, x0, x1 + 1


# Function to convert video frames into ASCII characters
def load_frames(path):

    # Get the boundaries of visible content
    y0, y1, x0, x1 = find_box(path)

    # Calculate the number of rows according to video proportions
    rows = int(COLS * (y1 - y0) / (x1 - x0) * 0.5)

    # Open the video again
    cap = cv2.VideoCapture(path)

    # Get video FPS (frames per second)
    # If FPS is unavailable, use 30 as default
    fps = cap.get(cv2.CAP_PROP_FPS) or 30

    # Lists to store video frames and their brightness
    raw, bright = [], []

    while True:

        # Read the next video frame
        ok, f = cap.read()

        # Stop when video ends
        if not ok:
            break

        # Crop the frame and convert it into grayscale
        g = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)

        # Calculate average brightness of the frame
        bright.append(g.mean())

        # Resize the frame according to required columns and rows
        small = cv2.resize(g, (COLS, rows), interpolation=cv2.INTER_AREA)

        # Store the resized frame as floating-point numbers
        raw.append(small.astype(np.float32))


    # Identify frames that are too dark
    dark = np.array(bright) < np.median(bright) * 0.4

    # Select frames that are not too dark
    good = np.stack([r for r, d in zip(raw, dark) if not d])

    # Find minimum and maximum brightness limits
    lo, hi = np.percentile(good, 2), np.percentile(good, 98)

    # Store final ASCII frames
    frames = []

    # Store the previous frame
    last = None

    # Process every frame
    for g, is_dark in zip(raw, dark):

        # If the current frame is black, use the previous frame
        if HIDE_BLACKOUTS and is_dark and last is not None:
            frames.append(last)
            continue

        # Normalize brightness values between 0 and 1
        g = np.clip((g - lo) / max(hi - lo, 1), 0, 1)

        # Convert brightness values into ASCII character indexes
        last = (g * (len(RAMP) - 1)).astype(int).tolist()

        # Add the converted frame to the final list
        frames.append(last)

    # Return all frames, FPS and number of rows
    return frames, fps, rows


# Main function: starts the ASCII animation
def main():

    # Initialize Pygame
    pygame.init()

    # Load converted frames from the video
    frames, fps, rows = load_frames(VIDEO)

    # Create font for displaying ASCII characters
    font = pygame.font.SysFont("consolas,menlo,dejavusansmono", 11)

    # Get character width and line height
    cw, ch = font.size("M")[0], font.get_linesize()

    # Create the animation window
    screen = pygame.display.set_mode((COLS * cw, rows * ch))

    # Set window title
    pygame.display.set_caption("ASCII Eyes")

    # Convert all ASCII characters into drawable images
    glyphs = [font.render(c, True, INK) for c in RAMP]


    # Generate random values for the character appearance effect
    # These values decide when each character becomes visible
    appear = np.random.default_rng(7).random((rows, COLS)).tolist()

    # Create a clock to control animation speed
    clock = pygame.time.Clock()

    # Store the animation start time
    start = pygame.time.get_ticks()

    # Keep the animation running
    running = True

    while running:

        # Check user events like closing the window
        for e in pygame.event.get():

            # Stop animation when window is closed
            if e.type == pygame.QUIT:
                running = False

            # Stop animation when ESC key is pressed
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                running = False

        # Calculate how much time has passed
        t = (pygame.time.get_ticks() - start) / 1000

        # Gradually reveal characters during the intro
        # Value increases from 0 to 1
        reveal = min(1.0, t / INTRO)

        # Select the current frame according to video FPS
        grid = frames[int(t * fps) % len(frames)]


        # Fill the window with background colour
        screen.fill(BG)

        # Go through every row
        for r in range(rows):

            # Go through every column
            for c in range(COLS):

                # Get the ASCII character index
                k = grid[r][c]

                # Display character if it is not blank
                # and its reveal time has arrived
                if k and appear[r][c] <= reveal:

                    # Draw the ASCII character on the screen
                    screen.blit(glyphs[k], (c * cw, r * ch))

        # Update the display window
        pygame.display.flip()

        # Control animation speed according to FPS
        clock.tick(fps)

    # Close Pygame after animation stops
    pygame.quit()


# Run the main function when this file is executed directly
if __name__ == "__main__":
    main()
```
