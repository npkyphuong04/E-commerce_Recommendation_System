from flask import Flask, request, render_template, session, redirect, url_for, jsonify, flash
import pandas as pd
import random
from flask_sqlalchemy import SQLAlchemy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

# Import recommendation engine
from recommendation_engine import (
    ContentBasedRecommender,
    CollaborativeFilteringRecommender,
    RecommendationEvaluator,
    run_recommendation_comparison
)

app = Flask(__name__)

# load files===========================================================================================================
trending_products = pd.read_csv("models/trending_products.csv")
train_data = pd.read_csv("models/clean_data.csv")

# Initialize recommendation models globally
content_recommender = ContentBasedRecommender()
cf_user_recommender = CollaborativeFilteringRecommender(method='user_based')
cf_item_recommender = CollaborativeFilteringRecommender(method='item_based')
recommendation_evaluator = RecommendationEvaluator()

# Train models on startup
print("🚀 Training recommendation models...")
content_recommender.fit(train_data)
cf_user_recommender.fit(train_data)
cf_item_recommender.fit(train_data)
print("✅ All recommendation models trained successfully!")

# database configuration---------------------------------------
app.secret_key = "alskdjfwoeieiurlskdjfslkdjf"
# Updated MySQL connection string with pymysql driver
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:@localhost/ecom"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = 86400  # 24 hours in seconds
db = SQLAlchemy(app)

# Decorator to require login for certain routes
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('You need to be logged in to access this page!', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# Define your model class for the 'signup' table
class Signup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False, unique=True)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)  # Increased from 100 to 255


# Recommendations functions============================================================================================
# Function to truncate product name
def truncate(text, length):
    if len(text) > length:
        return text[:length] + "..."
    else:
        return text


def content_based_recommendations(train_data, item_name, top_n=10):
    # Check if the item name exists in the training data
    if (item_name not in train_data['Name'].values):
        print(f"Item '{item_name}' not found in the training data.")
        return pd.DataFrame()

    # Create a TF-IDF vectorizer for item descriptions
    tfidf_vectorizer = TfidfVectorizer(stop_words='english')

    # Apply TF-IDF vectorization to item descriptions
    tfidf_matrix_content = tfidf_vectorizer.fit_transform(train_data['Tags'])

    # Calculate cosine similarity between items based on descriptions
    cosine_similarities_content = cosine_similarity(tfidf_matrix_content, tfidf_matrix_content)

    # Find the index of the item
    item_index = train_data[train_data['Name'] == item_name].index[0]

    # Get the cosine similarity scores for the item
    similar_items = list(enumerate(cosine_similarities_content[item_index]))

    # Sort similar items by similarity score in descending order
    similar_items = sorted(similar_items, key=lambda x: x[1], reverse=True)

    # Get the top N most similar items (excluding the item itself)
    top_similar_items = similar_items[1:top_n + 1]

    # Get the indices of the top similar items
    recommended_item_indices = [x[0] for x in top_similar_items]

    # Get the details of the top similar items
    recommended_items_details = train_data.iloc[recommended_item_indices][
        ['Name', 'ReviewCount', 'Brand', 'ImageURL', 'Rating']]

    return recommended_items_details


# routes===============================================================================
# List of predefined image URLs
random_image_urls = [
    "static/img/img_1.png",
    "static/img/img_2.png",
    "static/img/img_3.png",
    "static/img/img_4.png",
    "static/img/img_5.png",
    "static/img/img_6.png",
    "static/img/img_7.png",
    "static/img/img_8.png",
]


@app.route("/")
def index():
    # Create a list of random image URLs for each product
    random_product_image_urls = [random.choice(random_image_urls) for _ in range(len(trending_products))]
    price = [40, 50, 60, 70, 100, 122, 106, 50, 30, 50]

    # Get content-based recommendations if user is logged in
    content_based_recommendations_result = None
    if 'username' in session:
        # Get user's viewed products and cart products from session
        viewed_products = session.get('viewed_products', [])
        cart_products = []

        # Extract product names from cart
        cart_items = session.get('cart', [])
        for item in cart_items:
            cart_products.append(item.get('Name', ''))

        # Get personalized recommendations based on user's interaction history
        content_based_recommendations_result = get_user_based_recommendations(
            train_data, viewed_products, cart_products, top_n=8
        )

    return render_template('index.html',
                         trending_products=trending_products.head(8),
                         content_based_recommendations=content_based_recommendations_result,
                         truncate=truncate,
                         random_product_image_urls=random_product_image_urls,
                         random_price=random.choice(price))


def content_based_recommendations_func(train_data, item_name, top_n=10):
    """Content-based recommendation function from notebook"""
    try:
        # Check if the item name exists in the training data
        if item_name not in train_data['Name'].values:
            print(f"Item '{item_name}' not found in the training data.")
            return pd.DataFrame()

        # Create a TF-IDF vectorizer for item descriptions
        tfidf_vectorizer = TfidfVectorizer(stop_words='english')

        # Apply TF-IDF vectorization to item descriptions (using Tags column like in notebook)
        tfidf_matrix_content = tfidf_vectorizer.fit_transform(train_data['Tags'])

        # Calculate cosine similarity between items based on descriptions
        cosine_similarities_content = cosine_similarity(tfidf_matrix_content, tfidf_matrix_content)

        # Find the index of the item
        item_index = train_data[train_data['Name'] == item_name].index[0]

        # Get the cosine similarity scores for the item
        similar_items = list(enumerate(cosine_similarities_content[item_index]))

        # Sort similar items by similarity score in descending order
        similar_items = sorted(similar_items, key=lambda x: x[1], reverse=True)

        # Get the top N most similar items (excluding the item itself)
        top_similar_items = similar_items[1:top_n + 1]

        # Get the indices of the top similar items
        recommended_item_indices = [x[0] for x in top_similar_items]

        # Get the details of the top similar items
        recommended_items_details = train_data.iloc[recommended_item_indices][
            ['Name', 'ReviewCount', 'Brand', 'ImageURL', 'Rating']]

        return recommended_items_details
    except Exception as e:
        print(f"Error in content_based_recommendations: {str(e)}")
        return pd.DataFrame()


def get_popular_products(train_data, top_n=10):
    """Get popular products based on ratings and review counts"""
    try:
        # Calculate popularity score (rating * review count)
        popular_products = train_data.copy()
        popular_products['popularity_score'] = popular_products['Rating'] * popular_products['ReviewCount']

        # Sort by popularity score and get top products
        popular_products = popular_products.sort_values('popularity_score', ascending=False)

        return popular_products[['Name', 'ReviewCount', 'Brand', 'ImageURL', 'Rating']].head(top_n)
    except Exception as e:
        print(f"Error in get_popular_products: {str(e)}")
        return pd.DataFrame()


def get_user_based_recommendations(train_data, user_viewed_products, user_cart_products, top_n=8):
    """Get recommendations based on user's viewed and cart products"""
    try:
        all_user_products = list(set(user_viewed_products + user_cart_products))

        if not all_user_products:
            return get_popular_products(train_data, top_n)

        # Get recommendations for each product user has interacted with
        all_recommendations = pd.DataFrame()

        for product_name in all_user_products[-3:]:  # Use last 3 products for recommendations
            recommendations = content_based_recommendations_func(train_data, product_name, top_n)
            if not recommendations.empty:
                all_recommendations = pd.concat([all_recommendations, recommendations])

        if all_recommendations.empty:
            return get_popular_products(train_data, top_n)

        # Remove duplicates and products user has already seen/added
        all_recommendations = all_recommendations.drop_duplicates(subset=['Name'])
        all_recommendations = all_recommendations[~all_recommendations['Name'].isin(all_user_products)]

        return all_recommendations.head(top_n)

    except Exception as e:
        print(f"Error in get_user_based_recommendations: {str(e)}")
        return get_popular_products(train_data, top_n)


@app.route("/track_view", methods=['POST'])
def track_view():
    """Track user's product views for recommendations"""
    try:
        data = request.get_json()
        product_name = data.get('product_name')

        if 'viewed_products' not in session:
            session['viewed_products'] = []

        viewed_products = session['viewed_products']

        # Add product to viewed list (avoid duplicates)
        if product_name not in viewed_products:
            viewed_products.append(product_name)

        # Keep only last 10 viewed products
        if len(viewed_products) > 10:
            viewed_products = viewed_products[-10:]

        session['viewed_products'] = viewed_products
        session.modified = True

        return jsonify({'success': True, 'message': 'View tracked successfully'})
    except Exception as e:
        print(f"Error tracking view: {str(e)}")
        return jsonify({'success': False, 'message': str(e)})


@app.route("/main")
def main():
    return render_template('main.html', content_based_rec=None)


# routes
@app.route("/index")
def indexredirect():
    # Create a list of random image URLs for each product
    random_product_image_urls = [random.choice(random_image_urls) for _ in range(len(trending_products))]
    price = [40, 50, 60, 70, 100, 122, 106, 50, 30, 50]
    return render_template('index.html', trending_products=trending_products.head(8), truncate=truncate,
                           random_product_image_urls=random_product_image_urls,
                           random_price=random.choice(price))

@app.route("/recommendations", methods=['POST', 'GET'])
def recommendations():
    if request.method == 'POST':
        prod = request.form.get('prod')
        nbr = int(request.form.get('nbr'))
        content_based_rec = content_based_recommendations_func(train_data, prod, top_n=nbr)

        if content_based_rec.empty:
            message = "No recommendations available for this product."
            return render_template('main.html', message=message, content_based_rec=content_based_rec)
        else:
            random_product_image_urls = [random.choice(random_image_urls) for _ in range(len(content_based_rec))]
            price = [40, 50, 60, 70, 100, 122, 106, 50, 30, 50]
            return render_template('main.html', content_based_rec=content_based_rec, truncate=truncate,
                                   random_product_image_urls=random_product_image_urls,
                                   random_price=random.choice(price))
    else:
        return render_template('main.html', content_based_rec=None)


# New routes for Products and Cart functionality
@app.route("/products")
def products():
    # Get unique categories from train_data
    categories = train_data['Category'].unique()
    # Group products by category
    products_by_category = {}
    for category in categories:
        if category and str(category) != 'nan':
            products_by_category[category] = train_data[train_data['Category'] == category].to_dict('records')

    price = [40, 50, 60, 70, 100, 122, 106, 50, 30, 50, 35, 45, 55, 65, 75, 85, 95]
    return render_template('products.html', products_by_category=products_by_category,
                          truncate=truncate, random_prices=price)


@app.route("/get_cart_count")
def get_cart_count():
    cart_items = session.get('cart', [])
    total_quantity = sum(item['quantity'] for item in cart_items)
    return jsonify({'cart_count': total_quantity})


@app.route("/cart")
@login_required
def cart():
    cart_items = session.get('cart', [])
    total_amount = sum(item['price'] * item['quantity'] for item in cart_items)
    total_quantity = sum(item['quantity'] for item in cart_items)
    return render_template('cart.html', cart_items=cart_items,
                          total_amount=total_amount, total_quantity=total_quantity)


@app.route("/add_to_cart", methods=['POST'])
@login_required
def add_to_cart():
    try:
        print("=== ADD TO CART DEBUG ===")
        data = request.get_json()
        print(f"Received data: {data}")

        product = data.get('product')
        quantity = int(data.get('quantity', 1))

        print(f"Product: {product}")
        print(f"Quantity: {quantity}")

        # Initialize cart if not exists
        if 'cart' not in session:
            session['cart'] = []
            print("Initialized new cart")

        cart = session['cart']
        print(f"Current cart before adding: {cart}")

        # Clean product data - only keep necessary fields
        clean_product = {
            'Name': product.get('Name', ''),
            'Brand': product.get('Brand', ''),
            'Category': product.get('Category', ''),
            'Rating': float(product.get('Rating', 0)),
            'ReviewCount': int(product.get('ReviewCount', 0)),
            'ImageURL': product.get('ImageURL', ''),
            'Description': product.get('Description', 'No description available.'),
            'price': float(product.get('price', 0))
        }

        print(f"Clean product: {clean_product}")

        # Check if product already exists in cart
        found = False
        for item in cart:
            if item['Name'] == clean_product['Name']:
                item['quantity'] += quantity
                found = True
                print(f"Updated existing item: {item}")
                break

        if not found:
            clean_product['quantity'] = quantity
            cart.append(clean_product)
            print(f"Added new item to cart: {clean_product}")

        session['cart'] = cart
        session.modified = True
        print(f"Cart after adding: {session['cart']}")

        # Calculate total items in cart
        total_items = sum(item['quantity'] for item in cart)
        print(f"Total items in cart: {total_items}")

        return jsonify({
            'success': True,
            'message': 'Product added to cart successfully!',
            'total_items': total_items
        })

    except Exception as e:
        print(f"ERROR in add_to_cart: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})


@app.route("/remove_from_cart", methods=['POST'])
@login_required
def remove_from_cart():
    data = request.get_json()
    product_name = data.get('product_name')

    if 'cart' in session:
        cart = session['cart']
        session['cart'] = [item for item in cart if item['Name'] != product_name]
        session.modified = True

    return jsonify({'success': True, 'message': 'Product removed from cart!'})


@app.route("/update_cart_quantity", methods=['POST'])
@login_required
def update_cart_quantity():
    data = request.get_json()
    product_name = data.get('product_name')
    new_quantity = int(data.get('quantity'))

    if 'cart' in session:
        cart = session['cart']
        for item in cart:
            if item['Name'] == product_name:
                if new_quantity <= 0:
                    cart.remove(item)
                else:
                    item['quantity'] = new_quantity
                break
        session['cart'] = cart
        session.modified = True

    return jsonify({'success': True, 'message': 'Cart updated successfully!'})


# Authentication routes===============================================================================
@app.route("/signup", methods=['POST'])
def signup():
    try:
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        print(f"🔍 Registration attempt - Username: {username}, Email: {email}")

        # Validation
        if not username or not email or not password or not confirm_password:
            flash('All fields are required!', 'error')
            return redirect(url_for('index'))

        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('index'))

        if len(password) < 4:
            flash('Password must be at least 4 characters long!', 'error')
            return redirect(url_for('index'))

        # Check if user already exists
        existing_user = Signup.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists! Please choose a different username.', 'error')
            return redirect(url_for('index'))

        existing_email = Signup.query.filter_by(email=email).first()
        if existing_email:
            flash('Email already exists! Please use a different email.', 'error')
            return redirect(url_for('index'))

        # Hash password and create new user
        hashed_password = generate_password_hash(password)
        new_user = Signup(username=username, email=email, password=hashed_password)

        db.session.add(new_user)
        db.session.commit()

        print(f"✅ User registered successfully: {username}")
        flash(f'Account created successfully! You can now sign in with username: {username}', 'success')
        return redirect(url_for('index'))

    except Exception as e:
        print(f"❌ Error during registration: {str(e)}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        flash(f'Error creating account: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route("/signin", methods=['POST'])
def signin():
    try:
        username = request.form.get('username')
        password = request.form.get('password')

        print(f"🔍 Login attempt - Username: {username}")

        if not username or not password:
            flash('Username and password are required!', 'error')
            return redirect(url_for('index'))

        # Find user
        user = Signup.query.filter_by(username=username).first()

        if not user:
            print(f"❌ User '{username}' not found in database")
            flash('Username not found! Please check your username or sign up.', 'error')
            return redirect(url_for('index'))

        # Check password
        print(f"🔍 User found, checking password...")
        if check_password_hash(user.password, password):
            session['username'] = user.username
            session['user_id'] = user.id
            session.permanent = True  # Make session permanent
            print(f"✅ Login successful for user: {username}")
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('index'))
        else:
            print(f"❌ Invalid password for user: {username}")
            flash('Invalid password! Please try again.', 'error')
            return redirect(url_for('index'))

    except Exception as e:
        print(f"❌ Error during signin: {str(e)}")
        import traceback
        traceback.print_exc()
        flash(f'Error signing in: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route("/logout")
def logout():
    session.clear()
    flash('You have been logged out successfully!', 'success')
    return redirect(url_for('index'))


# New Advanced Recommendation Routes ===============================================================================

@app.route("/advanced_recommendations", methods=['GET', 'POST'])
def advanced_recommendations():
    """Route for advanced recommendations with algorithm comparison"""
    if request.method == 'POST':
        prod = request.form.get('prod')
        nbr = int(request.form.get('nbr', 10))
        algorithm = request.form.get('algorithm', 'both')  # 'content', 'collaborative', 'both'

        results = {}

        try:
            if algorithm in ['content', 'both']:
                # Content-based recommendations
                content_recs = content_recommender.recommend(prod, train_data, top_n=nbr)
                if not content_recs.empty:
                    results['content_based'] = content_recs.to_dict('records')
                else:
                    results['content_based'] = []

            if algorithm in ['collaborative', 'both']:
                # Collaborative filtering recommendations (item-based)
                cf_recs = cf_item_recommender.recommend_similar_items(prod, top_n=nbr)
                if cf_recs:
                    # Get product details for recommended items
                    cf_details = train_data[train_data['Name'].isin(cf_recs)]
                    results['collaborative'] = cf_details[['Name', 'Rating', 'ReviewCount', 'Brand', 'Category']].to_dict('records')
                else:
                    results['collaborative'] = []

            # Add random images and prices
            for key in results:
                for item in results[key]:
                    item['image_url'] = random.choice(random_image_urls)
                    item['price'] = random.choice([40, 50, 60, 70, 100, 122, 106, 50, 30, 50])

            return render_template('advanced_recommendations.html',
                                 results=results,
                                 product_name=prod,
                                 algorithm=algorithm,
                                 truncate=truncate)

        except Exception as e:
            flash(f'Error getting recommendations: {str(e)}', 'error')
            return render_template('advanced_recommendations.html',
                                 results={},
                                 error=str(e))

    return render_template('advanced_recommendations.html', results={})

@app.route("/algorithm_comparison")
def algorithm_comparison():
    """Display detailed algorithm comparison results"""
    try:
        # Load comparison results if they exist
        try:
            with open('comparison_results.json', 'r', encoding='utf-8') as f:
                comparison_data = json.load(f)
        except FileNotFoundError:
            # If no results exist, run comparison
            comparison_data = run_comparison_analysis()

        return render_template('algorithm_comparison.html',
                             comparison_data=comparison_data)

    except Exception as e:
        flash(f'Error loading comparison data: {str(e)}', 'error')
        return render_template('algorithm_comparison.html',
                             comparison_data={})

@app.route("/run_comparison_analysis")
def run_comparison_analysis():
    """Run fresh algorithm comparison analysis"""
    try:
        print("Running fresh comparison analysis...")

        # Run full comparison using the updated engine
        comparison_data = run_recommendation_comparison(train_data)

        # Save results with new structure
        with open('comparison_results.json', 'w', encoding='utf-8') as f:
            # Convert data to JSON-serializable format
            json_data = {
                'content_based': comparison_data.get('content_based', {}),
                'collaborative_filtering': comparison_data.get('collaborative_filtering', {}),
                'winner_analysis': comparison_data.get('winner_analysis', {}),
                'timestamp': pd.Timestamp.now().isoformat(),
                'evaluation_complete': True
            }
            json.dump(json_data, f, indent=2, ensure_ascii=False, default=str)

        flash('Phân tích hoàn tất! Xem kết quả so sánh chi tiết.', 'success')
        return redirect(url_for('algorithm_comparison'))

    except Exception as e:
        flash(f"Error in comparison analysis: {e}", 'error')
        return redirect(url_for('algorithm_comparison'))

@app.route("/personalized_recommendations")
@login_required
def personalized_recommendations():
    """Get personalized recommendations based on user behavior"""
    try:
        # Get user's interaction history
        viewed_products = session.get('viewed_products', [])
        cart_items = session.get('cart', [])
        cart_products = [item['Name'] for item in cart_items]

        results = {}

        if viewed_products or cart_products:
            # Content-based recommendations from user history
            content_recs = []
            for product in (viewed_products + cart_products)[-3:]:  # Last 3 interactions
                recs = content_recommender.recommend(product, train_data, top_n=5)
                if not recs.empty:
                    content_recs.extend(recs.to_dict('records'))

            # Remove duplicates and products already viewed/in cart
            seen_products = set(viewed_products + cart_products)
            unique_content_recs = []
            seen_names = set()

            for rec in content_recs:
                if rec['Name'] not in seen_products and rec['Name'] not in seen_names:
                    unique_content_recs.append(rec)
                    seen_names.add(rec['Name'])

            results['content_based'] = unique_content_recs[:8]

            # Collaborative filtering for registered users
            if 'username' in session:
                # Simulate user behavior for CF
                user_id = f"user_{session.get('user_id', 'default')}"
                cf_recs = cf_user_recommender.recommend_for_user(user_id, top_n=8)

                if cf_recs:
                    cf_details = train_data[train_data['Name'].isin(cf_recs)]
                    results['collaborative'] = cf_details[['Name', 'Rating', 'ReviewCount', 'Brand', 'Category']].to_dict('records')

        # Add random images and prices
        for key in results:
            for item in results[key]:
                item['image_url'] = random.choice(random_image_urls)
                item['price'] = random.choice([40, 50, 60, 70, 100, 122, 106, 50, 30, 50])

        return render_template('personalized_recommendations.html',
                             results=results,
                             viewed_count=len(viewed_products),
                             cart_count=len(cart_products),
                             truncate=truncate)

    except Exception as e:
        flash(f'Error getting personalized recommendations: {str(e)}', 'error')
        return render_template('personalized_recommendations.html', results={})

@app.route("/api/recommendation_stats")
def recommendation_stats():
    """API endpoint for recommendation statistics"""
    try:
        stats = {
            'total_products': len(train_data),
            'categories': len(train_data['Category'].unique()),
            'brands': len(train_data['Brand'].unique()),
            'avg_rating': float(train_data['Rating'].mean()),
            'total_reviews': int(train_data['ReviewCount'].sum()),
            'content_model_trained': hasattr(content_recommender, 'cosine_sim_matrix') and content_recommender.cosine_sim_matrix is not None,
            'cf_model_trained': hasattr(cf_user_recommender, 'user_item_matrix') and cf_user_recommender.user_item_matrix is not None
        }

        return jsonify(stats)

    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    try:
        # Tạo database tables nếu chưa có
        with app.app_context():
            try:
                db.create_all()
                print("✅ Database tables created successfully!")
            except Exception as db_error:
                print(f"⚠️  Database warning: {db_error}")
                print("App will still run but authentication features may not work")

        print("🚀 Starting Flask server...")
        print("📍 Access the app at: http://localhost:5000")
        print("🔗 Advanced Recommendations: http://localhost:5000/advanced_recommendations")
        print("📊 Algorithm Comparison: http://localhost:5000/algorithm_comparison")

        # Khởi chạy Flask server
        app.run(debug=True, host='127.0.0.1', port=5000, threaded=True)

    except Exception as e:
        print(f"❌ Error starting server: {e}")
        print("Trying alternative port...")
        try:
            app.run(debug=True, host='127.0.0.1', port=5001, threaded=True)
        except Exception as e2:
            print(f"❌ Failed to start on alternative port: {e2}")
            print("Please check if another process is using these ports")
