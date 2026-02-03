# Use an official Python 3.12 runtime as a parent image
FROM python:3.12-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the working directory
COPY requirements.txt .

# Install the Python dependencies
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the working directory
COPY . .

# Expose the port on which the app will run (default is 8000 for Uvicorn)
EXPOSE 8000

# Define the command to run the application using uvicorn
# Replace 'main:app' with your actual module and FastAPI/ASGI app instance name
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
