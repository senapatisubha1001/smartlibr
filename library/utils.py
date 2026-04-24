import qrcode
from io import BytesIO
from django.core.files import File


def generate_qr_code(data, box_size=8, border=2, fill_color='black', back_color='white'):
    """
    Generate a QR code image from the given data.
    
    Args:
        data (str): The data to encode in the QR code
        box_size (int): Size of each box in the QR code grid
        border (int): Width of the border (minimum 4 according to QR code spec)
        fill_color (str): Color of the QR code modules
        back_color (str): Background color
        
    Returns:
        BytesIO: Buffer containing the PNG image data
    """
    qr = qrcode.QRCode(box_size=box_size, border=border)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color=back_color)
    
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer


def get_qr_code_base64(data, box_size=8, border=2, fill_color='black', back_color='white'):
    """
    Generate a QR code and return it as a base64 encoded string.
    
    Args:
        data (str): The data to encode in the QR code
        box_size (int): Size of each box in the QR code grid
        border (int): Width of the border
        fill_color (str): Color of the QR code modules
        back_color (str): Background color
        
    Returns:
        str: Base64 encoded PNG image
    """
    import base64
    
    buffer = generate_qr_code(data, box_size, border, fill_color, back_color)
    qr_code_base64 = base64.b64encode(buffer.read()).decode()
    buffer.close()
    return qr_code_base64