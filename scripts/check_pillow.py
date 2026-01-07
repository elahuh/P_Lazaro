import sys
try:
    import PIL
    print('Pillow', PIL.__version__)
except Exception as e:
    print('PIL not available:', e)
