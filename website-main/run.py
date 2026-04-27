from app import create_app

#boiler plate
app = create_app()

#for serving
if __name__ == '__main__':
    app.run(host="0.0.0.0",port=8000)