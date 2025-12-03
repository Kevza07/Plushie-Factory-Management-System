# =============================================================== #
# Project: Plushie Factory Management System.                     #
# RFID + DHT11.                                                   #
# Student: Kevin González Gutiérrez.                              #
# Date: 02/12/25.                                                 #
# =============================================================== #

from database.conexion import obtener_conexion

def poblar_materiales():
    materiales = [
        # --- Fabrics ---
        ("Beige short plush fabric", "Short plush fabric in beige", 20, "meters", 5),
        ("Brown short plush fabric", "Short plush fabric in brown", 20, "meters", 5),
        ("Black short plush fabric", "Short plush fabric in black", 20, "meters", 5),
        ("White short plush fabric", "Short plush fabric in white", 20, "meters", 5),
        ("Grey short plush fabric", "Short plush fabric in grey", 20, "meters", 5),
        ("Pink short plush fabric", "Short plush fabric in pink", 20, "meters", 5),
        ("Beige long plush fabric", "Long plush fabric in beige", 20, "meters", 5),
        ("Brown long plush fabric", "Long plush fabric in brown", 20, "meters", 5),
        ("White long plush fabric", "Long plush fabric in white", 20, "meters", 5),
        ("Grey long plush fabric", "Long plush fabric in grey", 20, "meters", 5),
        ("Minky plush pink pastel", "Soft minky plush fabric in pink pastel", 15, "meters", 5),
        ("Minky plush blue pastel", "Soft minky plush fabric in blue pastel", 15, "meters", 5),
        ("Minky plush white", "Soft minky plush fabric in white", 15, "meters", 5),
        ("Minky plush grey", "Soft minky plush fabric in grey", 15, "meters", 5),
        ("Cotton beige", "Soft cotton fabric for plushies", 15, "meters", 5),
        ("Cotton pink", "Soft cotton fabric for plushies", 15, "meters", 5),
        ("Cotton blue", "Soft cotton fabric for plushies", 15, "meters", 5),
        ("Cotton green", "Soft cotton fabric for plushies", 15, "meters", 5),
        ("Cotton yellow", "Soft cotton fabric for plushies", 15, "meters", 5),
        ("Patterned cotton fabric", "Cotton fabric with patterns for plushies", 15, "meters", 5),
        ("Faux fur beige", "Faux fur fabric for plushies", 10, "meters", 5),
        ("Faux fur brown", "Faux fur fabric for plushies", 10, "meters", 5),
        ("Faux fur white", "Faux fur fabric for plushies", 10, "meters", 5),
        ("Faux fur grey", "Faux fur fabric for plushies", 10, "meters", 5),
        ("Velvet pink", "Velvet fabric for plushies", 10, "meters", 5),
        ("Velvet blue", "Velvet fabric for plushies", 10, "meters", 5),
        ("Velvet green", "Velvet fabric for plushies", 10, "meters", 5),
        ("Velvet purple", "Velvet fabric for plushies", 10, "meters", 5),
        ("Felt white", "Craft felt for plushie details", 30, "meters", 5),
        ("Felt black", "Craft felt for plushie details", 30, "meters", 5),
        ("Felt red", "Craft felt for plushie details", 30, "meters", 5),
        ("Felt blue", "Craft felt for plushie details", 30, "meters", 5),
        ("Felt yellow", "Craft felt for plushie details", 30, "meters", 5),
        ("Felt green", "Craft felt for plushie details", 30, "meters", 5),
        ("Glitter gold felt", "Gold glitter felt for decoration", 15, "meters", 5),
        ("Glitter silver felt", "Silver glitter felt for decoration", 15, "meters", 5),
        ("Glitter pink felt", "Pink glitter felt for decoration", 15, "meters", 5),
        ("Glitter blue felt", "Blue glitter felt for decoration", 15, "meters", 5),

        # --- Fillings ---
        ("Polyester fiber filling", "Standard polyester fiber filling for plushies", 15, "kg", 5),
        ("Siliconized polyester fiber", "Soft siliconized polyester fiber", 15, "kg", 5),
        ("Premium microfiber filling", "High quality soft microfiber", 15, "kg", 5),
        ("Foam pieces", "Chopped foam for stuffing", 10, "kg", 5),
        ("Memory foam pieces", "Memory foam for plushie stuffing", 10, "kg", 5),
        ("Polystyrene beads", "Plastic beads for weighted plushies", 8, "kg", 5),
        ("Synthetic sand", "Sand for weighted plushies", 5, "kg", 5),
        ("Cotton batting", "Cotton batting for softness", 10, "kg", 5),
        ("Wool stuffing", "Natural wool for plushies", 10, "kg", 5),
        ("Recycled fiber filling", "Eco-friendly fiber stuffing", 10, "kg", 5),

        # --- Threads ---
        ("White polyester thread", "Durable white polyester thread", 50, "spools", 5),
        ("Black polyester thread", "Durable black polyester thread", 50, "spools", 5),
        ("Red polyester thread", "Durable red polyester thread", 50, "spools", 5),
        ("Blue polyester thread", "Durable blue polyester thread", 50, "spools", 5),
        ("Thick embroidery thread", "Thick thread for decorative embroidery", 30, "spools", 5),
        ("Nylon sewing thread", "Strong nylon thread for sewing", 30, "spools", 5),
        ("Invisible thread", "Transparent thread for hidden stitching", 20, "spools", 5),
        ("Metallic gold thread", "Decorative metallic thread", 20, "spools", 5),
        ("Metallic silver thread", "Decorative metallic thread", 20, "spools", 5),
        ("Glow-in-the-dark thread", "Special glow thread", 20, "spools", 5),

        # --- Eyes & Noses ---
        ("Safety eyes 6mm", "Plastic safety eyes 6mm", 80, "pieces", 5),
        ("Safety eyes 8mm", "Plastic safety eyes 8mm", 80, "pieces", 5),
        ("Safety eyes 10mm", "Plastic safety eyes 10mm", 80, "pieces", 5),
        ("Safety eyes 12mm", "Plastic safety eyes 12mm", 80, "pieces", 5),
        ("Black triangular nose 8mm", "Small black plastic nose", 50, "pieces", 5),
        ("Black triangular nose 12mm", "Medium black plastic nose", 50, "pieces", 5),
        ("Red heart nose 10mm", "Red heart shaped nose", 50, "pieces", 5),
        ("Plastic pupils 5mm", "Small pupils for eyes", 100, "pieces", 5),
        ("Plastic pupils 8mm", "Medium pupils for eyes", 100, "pieces", 5),
        ("Plastic pupils 12mm", "Large pupils for eyes", 100, "pieces", 5),

        # --- Accessories ---
        ("Pink satin ribbon", "Satin ribbon for decoration", 40, "meters", 5),
        ("Red satin ribbon", "Satin ribbon for decoration", 40, "meters", 5),
        ("Blue satin ribbon", "Satin ribbon for decoration", 40, "meters", 5),
        ("Mini bows", "Small decorative bows", 100, "pieces", 5),
        ("Medium bows", "Medium decorative bows", 100, "pieces", 5),
        ("Tiny bells", "Small bells for plushies", 80, "pieces", 5),
        ("Mini scarf", "Small scarf for plushie", 20, "pieces", 5),
        ("Small buttons", "Buttons for decoration", 100, "pieces", 5),
        ("Large buttons", "Large buttons for decoration", 100, "pieces", 5),
        ("Decorative stars", "Plastic star decorations", 80, "pieces", 5),
        ("Mini hats", "Tiny hats for plushies", 50, "pieces", 5),

        # --- Tools ---
        ("Fabric scissors", "Scissors for cutting fabric", 20, "pieces", 5),
        ("Precision scissors", "Small scissors for detailed cutting", 20, "pieces", 5),
        ("Long sewing needles", "Needles for plushie sewing", 50, "pieces", 5),
        ("Embroidery needles", "Needles for embroidery", 50, "pieces", 5),
        ("Straight machine needles", "Needles for sewing machine", 50, "pieces", 5),
        ("Overlock machine needles", "Needles for overlock machine", 50, "pieces", 5),
        ("Pins with ball heads", "Pins for holding fabric", 200, "pieces", 5),
        ("Flat pins", "Flat pins for sewing", 200, "pieces", 5),
        ("Thimble", "Protective metal thimble", 20, "pieces", 5),
        ("Small cutter", "Cutter for precise cutting", 20, "pieces", 5),
        ("Glue gun", "Hot glue gun for fabric", 10, "pieces", 5),
        ("Glue sticks", "Hot glue sticks", 50, "pieces", 5),
        ("Measuring ruler", "Ruler for measuring fabric", 20, "pieces", 5),
        ("Cutting templates", "Templates for plush shapes", 20, "pieces", 5),
        ("Fabric pencil", "Pencil for marking fabric", 30, "pieces", 5),
        ("Fading marker", "Marker for temporary marks", 30, "pieces", 5),

                # --- More Fabrics ---
        ("Purple short plush fabric", "Short plush fabric in purple", 20, "meters", 5),
        ("Orange short plush fabric", "Short plush fabric in orange", 20, "meters", 5),
        ("Light blue short plush fabric", "Short plush fabric in light blue", 20, "meters", 5),
        ("Light pink short plush fabric", "Short plush fabric in light pink", 20, "meters", 5),
        ("Dark green plush fabric", "Dark green plush fabric for plushies", 20, "meters", 5),
        ("Dark blue plush fabric", "Dark blue plush fabric for plushies", 20, "meters", 5),
        ("Yellow plush fabric", "Yellow plush fabric for plushies", 20, "meters", 5),
        ("Red plush fabric", "Red plush fabric for plushies", 20, "meters", 5),
        ("Orange plush fabric", "Orange plush fabric for plushies", 20, "meters", 5),
        ("Light grey plush fabric", "Light grey plush fabric for plushies", 20, "meters", 5),

        # --- More Fillings ---
        ("Bean bag pellets", "Plastic pellets for bean bag plushies", 8, "kg", 5),
        ("Micro beads", "Tiny beads for soft plush weight", 5, "kg", 5),
        ("Foam sheets", "Foam sheets for stuffing", 10, "kg", 5),
        ("Shredded cotton", "Shredded cotton for softness", 10, "kg", 5),
        ("Hollow fiber filling", "Hollow polyester fiber for light plushies", 10, "kg", 5),
        ("Organic wool filling", "Natural wool for eco-friendly plushies", 10, "kg", 5),
        ("Recycled polyester fiber", "Eco-friendly polyester fiber", 10, "kg", 5),
        ("Foam cubes", "Small foam cubes for stuffing", 10, "kg", 5),
        ("Plush pellets", "Small plush pellets for weighted toys", 8, "kg", 5),
        ("Synthetic fiber rope", "Rope fibers for plush internal structure", 10, "meters", 5),

        # --- More Threads ---
        ("Green polyester thread", "Durable green polyester thread", 50, "spools", 5),
        ("Yellow polyester thread", "Durable yellow polyester thread", 50, "spools", 5),
        ("Orange polyester thread", "Durable orange polyester thread", 50, "spools", 5),
        ("Pink polyester thread", "Durable pink polyester thread", 50, "spools", 5),
        ("Beige cotton thread", "Cotton thread for plushies", 50, "spools", 5),
        ("Grey cotton thread", "Cotton thread for plushies", 50, "spools", 5),
        ("Brown cotton thread", "Cotton thread for plushies", 50, "spools", 5),
        ("Red embroidery thread", "Thread for decorative embroidery", 30, "spools", 5),
        ("Blue embroidery thread", "Thread for decorative embroidery", 30, "spools", 5),
        ("Black embroidery thread", "Thread for decorative embroidery", 30, "spools", 5),

        # --- More Eyes & Noses ---
        ("Safety eyes 14mm", "Plastic safety eyes 14mm", 80, "pieces", 5),
        ("Safety eyes 16mm", "Plastic safety eyes 16mm", 80, "pieces", 5),
        ("Brown triangular nose 10mm", "Brown small plastic nose", 50, "pieces", 5),
        ("Brown triangular nose 14mm", "Brown medium plastic nose", 50, "pieces", 5),
        ("Pink heart nose 10mm", "Pink heart shaped nose", 50, "pieces", 5),
        ("Plastic eyeballs", "Plastic eyeballs for plush toys", 100, "pieces", 5),
        ("Colored pupils 5mm", "Colored pupils for eyes", 100, "pieces", 5),
        ("Colored pupils 8mm", "Colored pupils for eyes", 100, "pieces", 5),
        ("Colored pupils 12mm", "Colored pupils for eyes", 100, "pieces", 5),
        ("Googly eyes small", "Small googly eyes for plushies", 100, "pieces", 5),

        # --- More Accessories ---
        ("Tiny hats blue", "Small hats for plushies", 50, "pieces", 5),
        ("Tiny hats pink", "Small hats for plushies", 50, "pieces", 5),
        ("Tiny scarves red", "Scarves for plushies", 50, "pieces", 5),
        ("Tiny scarves blue", "Scarves for plushies", 50, "pieces", 5),
        ("Mini bows red", "Decorative small red bows", 100, "pieces", 5),
        ("Mini bows blue", "Decorative small blue bows", 100, "pieces", 5),
        ("Mini bows pink", "Decorative small pink bows", 100, "pieces", 5),
        ("Mini bows yellow", "Decorative small yellow bows", 100, "pieces", 5),
        ("Tiny bells gold", "Small gold bells for plushies", 80, "pieces", 5),
        ("Tiny bells silver", "Small silver bells for plushies", 80, "pieces", 5),

        # --- More Tools ---
        ("Rotary cutter", "Rotary cutter for precise fabric cutting", 20, "pieces", 5),
        ("Cutting mat", "Mat for rotary cutter", 10, "pieces", 5),
        ("Awl tool", "Tool for making holes in fabric", 20, "pieces", 5),
        ("Needle threader", "Threading tool for needles", 20, "pieces", 5),
        ("Seam ripper", "Tool to remove stitches", 20, "pieces", 5),
        ("Tweezers", "Tweezers for tiny details", 20, "pieces", 5),
        ("Fabric weights", "Weights to hold fabric", 15, "pieces", 5),
        ("Cutting compass", "Tool for cutting curves", 10, "pieces", 5),
        ("Stitch counter", "Tool to count stitches", 10, "pieces", 5),
        ("Hand sewing kit", "Small kit with needles, threads, pins", 20, "pieces", 5),
    ]

    # ================= Insertar en BD =================
    conexion = obtener_conexion()
    if conexion is None:
        print("No se pudo conectar a la base de datos.")
        return

    try:
        cursor = conexion.cursor()
        for name, description, stock, unit, min_stock in materiales:
            cursor.execute("""
                INSERT INTO materials (name, description, stock_quantity, unit, min_stock)
                VALUES (:name, :description, :stock, :unit, :min_stock)
            """, [name, description, stock, unit, min_stock])
        conexion.commit()
        print(f"{len(materiales)} materials inserted successfully.")
    except Exception as e:
        print("Error inserting materials:", e)
    finally:
        cursor.close()
        conexion.close()

if __name__ == "__main__":
    poblar_materiales()