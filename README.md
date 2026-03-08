# EventShuffle 🚀

Scheduling made simple.

---

## 🛠 Tech Stack
* **Framework:** Django 6.x
* **Database:** PostgreSQL
* **Environment:** Docker / Docker Compose
* **Dependency Management:** `pip-tools` (pip-compile)

---

## Tech Decisions

There are no authenticated users in this service. Everything are as simple as possible

Serializers are ModelSerializers, probably some other serialzer class would be more 
meaningful as there was some custom coding needed.

## 🚀 Getting Started

### Prerequisites
* **Docker** and **Docker Compose** installed.

### Installation & Setup
1. **Clone the repository:**
   ```bash
   git clone [https://github.com/youruser/eventshuffle.git](https://github.com/youruser/eventshuffle.git)
   cd eventshuffle

2. **Build and start the containers:**

    ```bash
    docker-compose up --build

3. **Run Migrations:**

    ```bash
    docker-compose run --rm web python manage.py migrate

### Dependency Management
This project uses pip-tools to keep requirements pinned and secure. Do not edit requirements.txt directly.

1. **Adding new packages**
Add the package name to 
    ```bash
    requirement.in.

2. **Recompile the requirements file inside the container:**

    ```bash
    docker-compose run --rm web python -m piptools compile requirement.in -o requirements.txt

3. **Rebuild the image to include the new dependencies:**

    ```bash
    docker-compose build web