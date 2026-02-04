# import libraries for image handling, arrays, plotting visuals, and counting pixels
from PIL import Image
import numpy as np   
import matplotlib.pyplot as plt 
from collections import Counter  

def load_encrypted_image(image_path):
    # load the image from path and convert it into a numpy array
    img = Image.open(image_path)

    # returns image as a 2D or 3D numpy array
    return np.array(img)

def analyze_pixel_frequencies(image_array):
    # This counts how many times each pixel appears in the image. Identical pixels will be counted together for repeated blocks.
    if len(image_array.shape) == 3:
        # this converts each pixel to a tuple so it can be counted
        pixels = [tuple(p) for p in image_array.reshape(-1, image_array.shape[2])]
    else:  # flattens the image into a gray image
        pixels = image_array.flatten()
    return Counter(pixels)

def create_colored_ecb_visualization(image_array, freq_counter):
    # this assign colors based on the frequency of the pixel to show a pattern.
    height, width = image_array.shape[:2]
    colored_img = np.zeros((height, width, 3), dtype=np.uint8)

    # using a for loop to find frequencies and assigning them colors
    for y in range(height):
        for x in range(width):
            pixel = tuple(image_array[y, x]) if len(image_array.shape) == 3 else image_array[y, x]
            freq = freq_counter[pixel]

            # white for pixels that occur the most
            if freq >= 80:
                colored_img[y, x] = [255, 255, 255]

            # red for pixels that occur more than or equal to 50
            elif freq >= 50:
                colored_img[y, x] = [255, 0, 0]   

            # green for pixels that occur more than or equal to 30
            elif freq >= 30:
                colored_img[y, x] = [0, 255, 0]   

            # blue for pixels that occur more than or equal to 20
            elif freq >= 20:
                colored_img[y, x] = [0, 0, 255]

            # yellow for pixels that occur more than or equal to 10
            elif freq >= 10:
                colored_img[y, x] = [255, 255, 0]

            # purpleish for everything else/ rare pixels
            else:
                colored_img[y, x] = [255, 0, 255]  
    return colored_img

def main():
    # loading the image, creating the png, and saving it to the same file.
    
    image_path = r"C:\Users\aruka\Downloads\2025project1_2025952848_TeresaDan\clue.png"
    
    try:
        image_array = load_encrypted_image(image_path)
        freq_counter = analyze_pixel_frequencies(image_array)
        
        # creating the png and saving it to file
        print("creating colored ecb image.")
        colored_img = create_colored_ecb_visualization(image_array, freq_counter)
        Image.fromarray(colored_img).save(image_path.replace("clue.png", "ecb_colored.png"))
        print("Saved ecb_colored.png")
        
    # error exception handling in case no file was found
    except FileNotFoundError:
        print(f"Error: Could not find the image at {image_path}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
