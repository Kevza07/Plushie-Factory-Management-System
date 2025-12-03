# =============================================================== #
# Project: Plushie Factory Management System.                     #
# RFID + DHT11.                                                   #
# Student: Kevin González Gutiérrez.                              #
# Date: 02/12/25.                                                 #
# =============================================================== #

from database.conexion import obtener_conexion

def poblar_products():
    products = [
        ("Panda Bear", "Soft and adorable panda bear plush toy", 350.00, 10),
        ("Pink Rabbit", "Pink rabbit plush toy with long ears", 250.00, 15),
        ("Blue Dolphin", "Dolphin plush toy with shiny texture", 480.50, 8),
        ("Grey Koala", "Small koala with plush ears", 180.90, 22),
        ("Green Dragon", "Mystical dragon with felt wings", 620.00, 5),
        ("Traveling Penguin", "Penguin with scarf and miniature suitcase", 310.00, 18),
        ("Stellar Unicorn", "Unicorn plush toy with metallic horn", 550.00, 7),
        ("Curious Fox", "Orange fox with a fluffy tail", 290.00, 13),
        ("Mane Lion", "Large lion with a wool mane", 750.00, 3),
        ("Black Cat", "Lucky black cat, medium size", 220.00, 25),
        ("Dachshund Dog", "Long, soft Dachshund plush toy", 380.00, 9),
        ("Reversible Octopus", "Small octopus with two faces (happy/sad)", 150.00, 40),
        ("Tough Rhinoceros", "Rhinoceros made of resistant fabric", 410.50, 6),
        ("Cloudy Sheep", "Sheep with extra soft wool", 330.00, 20),
        ("Tall Giraffe", "Giraffe with long neck and embroidered patterns", 490.00, 11),
        ("Easter Bunny", "White rabbit with an egg basket", 280.00, 0),
        ("Striped Tiger", "Tiger plush toy with realistic details", 520.00, 4),
        ("Small Hamster", "Miniature hamster with chubby cheeks", 120.00, 35),
        ("Giant Squid", "Purple squid with long tentacles", 590.00, 2),
        ("Wise Owl", "Night owl with large felt eyes", 270.00, 17),
        ("Rubber Duck", "Plush toy based on a classic rubber duck", 160.00, 30),
        ("Rainbow Snake", "Long and colorful snake", 390.00, 8),
        ("Clownfish", "Nemo with vibrant colors", 210.00, 19),
        ("Snowy Polar Bear", "White polar bear with soft fur", 420.00, 12),
        ("Mini Polar Cub", "Small polar bear cub plush", 180.00, 25),
        ("Golden Retriever Puppy", "Cute dog plush with floppy ears", 260.00, 18),
        ("Husky Dog", "Husky with blue embroidered eyes", 350.00, 10),
        ("Baby Elephant", "Small elephant with big ears", 300.00, 20),
        ("Fluffy Alpaca", "Soft alpaca plush with wool texture", 380.00, 15),
        ("Brown Beaver", "Beaver plush toy with flat tail", 240.00, 22),
        ("Jungle Monkey", "Monkey plush toy with long limbs", 270.00, 17),
        ("Space Alien", "Alien plush toy with big green eyes", 310.00, 14),
        ("Baby Dinosaur", "Small dinosaur plush with cute spikes", 230.00, 28),
        ("Triceratops Plush", "Blue triceratops plush toy", 350.00, 9),
        ("T-Rex Plush", "Red T-Rex plush with embroidered teeth", 420.00, 6),
        ("Blue Whale", "Large whale plush toy", 520.00, 5),
        ("Narwhal Plush", "Narwhal with soft shiny horn", 330.00, 11),
        ("Sea Turtle", "Green turtle plush with stitched shell", 260.00, 20),
        ("Baby Seal", "Round seal plush with smooth texture", 210.00, 30),
        ("Fennec Fox", "Desert fox with oversized ears", 290.00, 13),
        ("Brown Horse", "Horse plush toy with yarn mane", 310.00, 12),
        ("Unicorn Keychain", "Mini unicorn plush keychain", 90.00, 40),
        ("Dragon Keychain", "Small red dragon keychain plush", 95.00, 35),
        ("Mini Bunny Keychain", "Small rabbit keychain plush", 80.00, 45),
        ("Bat Plush", "Black bat with open wings", 230.00, 22),
        ("Grey Wolf", "Wolf plush toy with soft fur", 360.00, 10),
        ("Squirrel Plush", "Brown squirrel with fluffy tail", 210.00, 28),
        ("Red Panda", "Adorable red panda plush", 330.00, 16),
        ("Sleepy Sloth", "Sloth plush toy with relaxed expression", 310.00, 12),
        ("Chocolate Bear", "Brown bear plush with a bow tie", 240.00, 25),
        ("Valentine Bear", "White bear with a heart pillow", 290.00, 18),
        ("Birthday Unicorn", "Colorful unicorn with birthday hat", 350.00, 10),
        ("Blue Phoenix", "Fantasy bird plush with shiny feathers", 480.00, 5),
        ("Rainbow Dragon", "Colorful dragon plush with soft belly", 520.00, 4),
        ("Corgi Dog", "Corgi plush toy with short legs", 260.00, 20),
        ("Baby Pig", "Pink pig plush toy with embroidered nostrils", 180.00, 30),
        ("Cow Plush", "Cow plush with black spots", 220.00, 26),
        ("Shepherd Dog", "German shepherd plush toy", 320.00, 14),
        ("Friendly Shark", "Grey shark plush with cartoon face", 260.00, 19),
        ("Otter Plush", "Cute otter holding a small heart", 250.00, 21),
        ("Parrot Plush", "Colorful parrot with long tail feathers", 300.00, 16),
        ("Frost Penguin", "Penguin with blue winter scarf", 290.00, 22),
        ("Sun Bear", "Bear plush with yellow chest mark", 350.00, 11),
        ("Little Chick", "Yellow chick plush toy", 130.00, 40),
        ("Rooster Plush", "Rooster plush with colorful crest", 200.00, 18),
        ("Fuzzy Caterpillar", "Multicolor caterpillar plush", 180.00, 30),
        ("Snail Plush", "Cute snail with soft spiral shell", 160.00, 32),
        ("Fairy Mouse", "Mouse plush with wings and tiny wand", 210.00, 27),
        ("Knight Teddy", "Teddy bear dressed as a knight", 380.00, 9),
        ("Princess Kitty", "Cat plush dressed with a tiny crown", 360.00, 8),
        ("Magic Wizard Bear", "Bear wearing wizard hat and cape", 420.00, 7),
        ("Pumpkin Cat", "Cat plush toy with pumpkin costume", 290.00, 20),
    ]

    # ================= Insertar en BD =================
    conexion = obtener_conexion()
    if conexion is None:
        print("Could not connect to the database.")
        return

    try:
        cursor = conexion.cursor()
        for name, description, price, stock in products:
            cursor.execute("""
                INSERT INTO products (name, description, price, stock_quantity)
                VALUES (:name, :description, :price, :stock)
            """, [name, description, price, stock])

        conexion.commit()
        print(f"{len(products)} products inserted successfully.")
    except Exception as e:
        print("Error inserting products:", e)
    finally:
        cursor.close()
        conexion.close()

if __name__ == "__main__":
    poblar_products()
