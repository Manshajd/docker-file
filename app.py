import os
import uuid
import qrcode
from flask import Flask, request, render_template, send_file
import boto3

# Your AWS credentials and S3 bucket name
S3_BUCKET = "cloud-photo-upload"
S3_KEY = "YOUR_AWS_ACCESS_KEY_ID"
S3_SECRET = "YOUR_AWS_SECRET_ACCESS_KEY"

app = Flask(__name__)

s3_client = boto3.client(
    "s3",
    aws_access_key_id=S3_KEY,
    aws_secret_access_key=S3_SECRET
)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    file = request.files['file']
    if not file:
        return "No file selected."

    # Create a unique filename
    filename = f"{uuid.uuid4()}-{file.filename}"

    try:
        # Upload the file to S3
        s3_client.upload_fileobj(
            file,
            S3_BUCKET,
            filename
        )

        # Generate a pre-signed URL for the uploaded file
        presigned_url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': S3_BUCKET, 'Key': filename},
            ExpiresIn=3600  # URL expires in 1 hour
        )

        # Generate QR code
        qr_img = qrcode.make(presigned_url)
        qr_img_path = f"static/qr-{filename}.png"
        qr_img.save(qr_img_path)

        return render_template(
            'result.html',
            presigned_url=presigned_url,
            qr_code_path=qr_img_path
        )

    except Exception as e:
        return f"An error occurred: {e}"

if __name__ == '__main__':
    if not os.path.exists('static'):
        os.makedirs('static')
    app.run(host='0.0.0.0', port=5000, debug=True)