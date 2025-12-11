from PIL import Image
from PIL.ExifTags import TAGS

def extract_image_metadata(file_path):
    try:
        image = Image.open(file_path)
        info = image._getexif()
        if not info:
            return {}

        metadata = {}
        for tag, value in info.items():
            tagname = TAGS.get(tag, tag)
            metadata[tagname] = value
        return metadata
    except Exception:
        return {}