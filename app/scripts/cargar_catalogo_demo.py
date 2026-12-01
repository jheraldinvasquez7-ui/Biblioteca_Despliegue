"""Carga 25 clasicos de dominio publico como catalogo inicial de demostracion."""
from sqlalchemy import func, select

from app.core.database import SessionLocal
from app.models.autor import Autor
from app.models.categoria import Categoria
from app.models.libro import Libro


AUTORES = {
    "Miguel de Cervantes Saavedra": ("Espana", 1547),
    "Jane Austen": ("Reino Unido", 1775),
    "Mary Shelley": ("Reino Unido", 1797),
    "Bram Stoker": ("Irlanda", 1847),
    "Oscar Wilde": ("Irlanda", 1854),
    "Lewis Carroll": ("Reino Unido", 1832),
    "Arthur Conan Doyle": ("Reino Unido", 1859),
    "Louisa May Alcott": ("Estados Unidos", 1832),
    "Charlotte Brontë": ("Reino Unido", 1816),
    "Emily Brontë": ("Reino Unido", 1818),
    "Victor Hugo": ("Francia", 1802),
    "Alexandre Dumas": ("Francia", 1802),
    "León Tolstói": ("Rusia", 1828),
    "Fiódor Dostoyevski": ("Rusia", 1821),
    "Robert Louis Stevenson": ("Reino Unido", 1850),
    "Frances Hodgson Burnett": ("Reino Unido", 1849),
    "L. Frank Baum": ("Estados Unidos", 1856),
    "Jack London": ("Estados Unidos", 1876),
    "Julio Verne": ("Francia", 1828),
    "Daniel Defoe": ("Reino Unido", 1660),
    "Jonathan Swift": ("Irlanda", 1667),
}


# titulo, ISBN de una edicion catalogada, primera publicacion, autor,
# descripcion original en espanol, portada Open Library, categorias
LIBROS = [
    ("Don Quijote de la Mancha", "9781151119230", 1605, "Miguel de Cervantes Saavedra",
     "Un hidalgo manchego sale en busca de aventuras junto a Sancho Panza. Una novela sobre ideales, amistad y la frontera entre la imaginación y la realidad.",
     14428305, ("novela", "historia")),
    ("Orgullo y prejuicio", "9781989743966", 1813, "Jane Austen",
     "Elizabeth Bennet y Fitzwilliam Darcy deben revisar sus primeras impresiones mientras sus familias navegan las normas sociales y los asuntos del corazón.",
     14348537, ("romance", "novela")),
    ("Frankenstein", "9781694758446", 1818, "Mary Shelley",
     "El joven Victor Frankenstein desafía los límites de la ciencia y debe afrontar las consecuencias de dar vida a una criatura abandonada.",
     12356249, ("ciencia ficción", "misterio")),
    ("Drácula", "9798593150103", 1897, "Bram Stoker",
     "Diarios y cartas reconstruyen la lucha de un grupo de amigos frente a una presencia misteriosa que amenaza Londres.",
     12216503, ("misterio", "novela")),
    ("El retrato de Dorian Gray", "9798568692966", 1890, "Oscar Wilde",
     "Un joven conserva su apariencia mientras un retrato guarda las huellas de sus decisiones. Una reflexión sobre la belleza, la vanidad y la responsabilidad.",
     14314858, ("novela", "filosofía")),
    ("Alicia en el país de las maravillas", "9798523705885", 1865, "Lewis Carroll",
     "Alicia sigue a un conejo blanco y llega a un mundo fantástico donde el lenguaje, la lógica y el tamaño cambian a cada paso.",
     10527843, ("fantasía", "infantil")),
    ("Las aventuras de Sherlock Holmes", "9781519344427", 1892, "Arthur Conan Doyle",
     "Una colección de investigaciones en las que Sherlock Holmes y el doctor Watson resuelven enigmas mediante la observación y el razonamiento.",
     6717853, ("misterio", "novela")),
    ("Mujercitas", "9781977544711", 1868, "Louisa May Alcott",
     "Las hermanas March crecen, aprenden y persiguen sus propios sueños mientras comparten alegrías y dificultades en familia.",
     8775559, ("juvenil", "novela")),
    ("Jane Eyre", "9780396082590", 1847, "Charlotte Brontë",
     "Jane construye una vida independiente y encuentra afecto y secretos en Thornfield Hall, sin renunciar a su dignidad ni a sus convicciones.",
     8235363, ("romance", "novela")),
    ("Cumbres borrascosas", "9781699139646", 1847, "Emily Brontë",
     "En los paramos de Yorkshire, una historia de pasiones intensas y resentimientos atraviesa generaciones y transforma a dos familias.",
     12818862, ("romance", "novela")),
    ("Los miserables", "9781561799695", 1862, "Victor Hugo",
     "Jean Valjean intenta empezar de nuevo en una sociedad marcada por la pobreza y la injusticia, mientras el inspector Javert sigue sus pasos.",
     12721865, ("historia", "novela")),
    ("El conde de Montecristo", "9781467775298", 1844, "Alexandre Dumas",
     "Tras una traición, Edmond Dantès escapa de una prisión y regresa con una nueva identidad para descubrir la verdad y ajustar cuentas.",
     8851690, ("novela",)),
    ("Los tres mosqueteros", "9789620830150", 1844, "Alexandre Dumas",
     "D'Artagnan llega a París decidido a convertirse en mosquetero y encuentra aliados en Athos, Porthos y Aramis, en medio de intrigas y duelos.",
     14564075, ("novela", "historia")),
    ("Guerra y paz", "9780140622690", 1869, "León Tolstói",
     "Varias familias rusas viven amores, cambios y pérdidas mientras las guerras napoleónicas alteran su mundo y sus planes.",
     12621906, ("historia", "novela")),
    ("Crimen y castigo", "9781616000653", 1866, "Fiódor Dostoyevski",
     "Raskolnikov intenta justificar un crimen con sus ideas, pero la culpa y sus encuentros con otras personas ponen a prueba sus convicciones.",
     15183762, ("misterio", "filosofía")),
    ("Anna Karenina", "9780140449174", 1877, "León Tolstói",
     "La vida de Anna y la de quienes la rodean exploran el amor, la familia y las expectativas sociales en la Rusia del siglo XIX.",
     2560652, ("romance", "novela")),
    ("La isla del tesoro", "9785050054708", 1883, "Robert Louis Stevenson",
     "Jim Hawkins encuentra un mapa que lo lleva a una expedición llena de peligros, piratas y decisiones que pondrán a prueba su valor.",
     13859660, ("novela", "juvenil")),
    ("El jardín secreto", "9781548445522", 1911, "Frances Hodgson Burnett",
     "Mary descubre un jardín cerrado y, junto a nuevos amigos, transforma ese espacio olvidado en un lugar de crecimiento y esperanza.",
     12622062, ("infantil", "novela")),
    ("El maravilloso mago de Oz", "9781520209166", 1900, "L. Frank Baum",
     "Dorothy y su perro Toto recorren Oz buscando el camino a casa y conocen compañeros que también desean encontrar lo que creen necesitar.",
     552443, ("fantasía", "infantil")),
    ("La llamada de lo salvaje", "9781549666247", 1903, "Jack London",
     "Buck pasa de una vida doméstica a los territorios del norte, donde aprende a adaptarse a la naturaleza y a confiar en sus instintos.",
     12393037, ("novela",)),
    ("Veinte mil leguas de viaje submarino", "9780603062605", 1869, "Julio Verne",
     "El profesor Aronnax y sus compañeros exploran las profundidades a bordo del Nautilus, un submarino extraordinario comandado por el capitán Nemo.",
     10817535, ("ciencia ficción", "novela")),
    ("La vuelta al mundo en ochenta dias", "9781534792999", 1872, "Julio Verne",
     "Phileas Fogg apuesta que puede dar la vuelta al mundo en ochenta días y emprende un viaje contrarreloj lleno de imprevistos.",
     10817535, ("novela",)),
    ("Robinson Crusoe", "9781974694525", 1719, "Daniel Defoe",
     "Tras un naufragio, Robinson debe organizar su supervivencia en una isla desierta y aprender a convivir con la soledad y lo inesperado.",
     368541, ("novela",)),
    ("Los viajes de Gulliver", "9798772431078", 1726, "Jonathan Swift",
     "Los viajes de Lemuel Gulliver lo llevan a sociedades extraordinarias que permiten observar con humor las costumbres y contradicciones humanas.",
     12717083, ("fantasía", "novela")),
    ("Nuestra Señora de París", "9781587261428", 1831, "Victor Hugo",
     "En el París medieval, las vidas de Esmeralda, Quasimodo y Claude Frollo se cruzan alrededor de la catedral y de sus desigualdades.",
     8015311, ("historia", "novela")),
]


def main() -> None:
    isbn_set = {book[1] for book in LIBROS}
    if len(isbn_set) != len(LIBROS):
        raise SystemExit("El catalogo de demostracion contiene ISBN duplicados.")

    with SessionLocal() as db:
        existing = set(db.scalars(select(Libro.isbn)).all())
        if isbn_set.issubset(existing):
            print("El catalogo de demostracion ya estaba cargado; no se realizaron cambios.")
            return
        if existing:
            raise SystemExit(
                "La base ya contiene libros. No se cargaron datos para evitar mezclar "
                "el catalogo de demostracion con registros existentes."
            )

        category_rows = db.scalars(select(Categoria)).all()
        category_by_name = {category.nombre.casefold(): category for category in category_rows}
        required_categories = {name.casefold() for book in LIBROS for name in book[6]}
        missing_categories = required_categories - category_by_name.keys()
        if missing_categories:
            raise SystemExit(
                "Faltan categorias: {}. Ejecute primero alembic upgrade head.".format(
                    ", ".join(sorted(missing_categories))
                )
            )

        authors_by_name = {author.nombre: author for author in db.scalars(select(Autor)).all()}
        created_authors = 0
        for name, (nationality, birth_year) in AUTORES.items():
            if name not in authors_by_name:
                author = Autor(nombre=name, nacionalidad=nationality, anio_naci=birth_year)
                db.add(author)
                authors_by_name[name] = author
                created_authors += 1

        db.flush()
        for title, isbn, year, author_name, description, cover_id, category_names in LIBROS:
            db.add(
                Libro(
                    titulo=title,
                    descripcion=description,
                    isbn=isbn,
                    anio_publicacion=year,
                    ejemplares=3,
                    autor=authors_by_name[author_name],
                    portada_url="https://covers.openlibrary.org/b/id/{}-L.jpg".format(cover_id),
                    categorias=[category_by_name[name.casefold()] for name in category_names],
                )
            )

        db.commit()
        total_books = db.scalar(select(func.count()).select_from(Libro))
        total_authors = db.scalar(select(func.count()).select_from(Autor))
        print(
            "Catalogo agregado: {} libros, {} autores creados. Total actual: {} libros y {} autores.".format(
                len(LIBROS), created_authors, total_books, total_authors
            )
        )


if __name__ == "__main__":
    main()
