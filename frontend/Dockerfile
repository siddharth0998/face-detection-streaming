FROM node:22-alpine

WORKDIR /app

# Copy package files and install dependencies
COPY package*.json ./
RUN npm install

# Copy the rest of the frontend code
COPY . .

# Expose the port React/Vite runs on
EXPOSE 3000

# Start the Vite development server and expose it to the Docker network
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "3000"]