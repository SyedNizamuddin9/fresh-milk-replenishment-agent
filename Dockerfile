

#use a slim python runtime
FROM python:3.13-slim

#set the working directory
WORKDIR /app

#copy the requirements file
COPY requirements.txt .

#Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

#copy the project files to the container
COPY app ./app
COPY data ./data

#expose the port for the API
EXPOSE 8000

#start the fast api app
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
