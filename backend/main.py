from app import app
import routing

if __name__ == "__main__":
    app.run(debug=True,
            ssl_context=('../cert/localhost+2.pem', '../cert/localhost+2-key.pem'))