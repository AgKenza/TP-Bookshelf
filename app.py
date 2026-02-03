""" from flask import Flask, render_template

app = Flask(__name__)
app.secret_key = 'ma_cle_secrete' # Utile pour plus tard

# Notre base de données temporaire
BOOKS = [
    {"id": 1, "title": "Le Petit Prince", "author": "St-Exupéry", "year": 1943},
    {"id": 2, "title": "1984", "author": "George Orwell", "year": 1949},
    {"id": 3, "title": "Le Seigneur des Anneaux", "author": "J.R.R. Tolkien", "year": 1954}
]

@app.route('/')
def index():
    # On demande à Flask d'afficher index.html en lui passant la liste des livres
    return render_template('index.html', books=BOOKS)

@app.route('/login')
def login():
    # On demande à Flask d'afficher la page de connexion
    return render_template('login.html')

if __name__ == '__main__':
    app.run(debug=True) """

from flask import Flask, render_template, request, redirect, session, flash

app = Flask(__name__)
app.secret_key = 'tp_secret_key_123'

BOOKS = [
    {"id": 1, "title": "Le Petit Prince", "author": "St-Exupéry", "year": 1943},
    {"id": 2, "title": "1984", "author": "George Orwell", "year": 1949},
    {"id": 3, "title": "Le Seigneur des Anneaux", "author": "J.R.R. Tolkien", "year": 1954}
]

@app.route('/')
def index():
    if 'user' not in session:
        return redirect('/login')

    # --- 1. RÉCUPÉRATION DES PARAMÈTRES (Recherche & Filtre) ---
    query = request.args.get('q', '').lower()
    author_filter = request.args.get('author', '')
    
    # --- 2. FILTRAGE DE LA LISTE ---
    # On commence avec tous les livres
    filtered_books = BOOKS
    
    # Si on a tapé un titre dans la barre de recherche
    if query:
        filtered_books = [b for b in filtered_books if query in b['title'].lower()]
    
    # Si on a sélectionné un auteur dans le menu déroulant
    if author_filter:
        filtered_books = [b for b in filtered_books if b['author'] == author_filter]

    # --- 3. LOGIQUE DE PAGINATION ---
    page = int(request.args.get('page', 1)) # Page actuelle (1 par défaut)
    per_page = 5 # Nombre de livres par page
    total = len(filtered_books)
    
    start = (page - 1) * per_page
    end = start + per_page
    paginated_books = filtered_books[start:end]
    
    total_pages = (total // per_page) + (1 if total % per_page > 0 else 0)

    # Liste des auteurs uniques pour le formulaire de filtrage
    authors = sorted(list(set(b['author'] for b in BOOKS)))

    return render_template('index.html',
                        books=paginated_books,
                        authors=authors,
                        page=page,
                        total_pages=total_pages,
                        current_query=query,
                        current_author=author_filter)
    

@app.route('/login', methods=['GET', 'POST'])
def login():
    print(f"--- Requête reçue : {request.method} ---") # Pour débugger
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        print(f"Tentative : {username} / {password}") # Pour débugger
        
        if username == "admin" and password == "secret":
            session['user'] = username
            flash("Bienvenue !", "success")
            return redirect('/')
        else:
            flash("Identifiants incorrects", "error")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

# VOIR LE DÉTAIL
@app.route('/book/<int:id>')
def book_detail(id):
    if 'user' not in session: return redirect('/login')
    # On cherche le livre dans la liste par son ID
    book = next((b for b in BOOKS if b['id'] == id), None)
    if not book: return "Livre non trouvé", 404
    return render_template('detail.html', book=book)

# SUPPRIMER
@app.route('/book/delete/<int:id>', methods=['POST'])
def delete_book(id):
    if 'user' not in session: return redirect('/login')
    global BOOKS
    BOOKS = [b for b in BOOKS if b['id'] != id]
    flash("Livre supprimé !", "success")
    return redirect('/')

# ÉDITER (Modifier)
@app.route('/book/edit/<int:id>', methods=['GET', 'POST'])
def edit_book(id):
    if 'user' not in session: return redirect('/login')
    book = next((b for b in BOOKS if b['id'] == id), None)
    if request.method == 'POST':
        book['title'] = request.form.get('title')
        book['author'] = request.form.get('author')
        flash("Modifié avec succès !", "success")
        return redirect('/')
    return render_template('edit.html', book=book)

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500

# --- GESTION DES ERREURS ---

@app.errorhandler(404)
def page_not_found(e):
    # On renvoie le template 404.html et le code statut 404
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    # On renvoie le template 500.html et le code statut 500
    return render_template('500.html'), 500

# Cette ligne doit TOUJOURS rester la toute dernière du fichier
if __name__ == '__main__':
    app.run(debug=True, port=5000)
    
if __name__ == '__main__':
    app.run(debug=True, port=5000) # On change de port (5001) pour forcer le rafraîchissement