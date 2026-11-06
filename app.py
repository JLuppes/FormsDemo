from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

app = Flask(__name__)

app.secret_key = 'top-secret'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///guestlist.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    quan = db.Column(db.Integer, nullable=False)
    comments = db.Column(db.Text)
    rel = db.Column(db.String(50), nullable=False)
    accommodations = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))


with app.app_context():
    db.create_all()


@app.route('/')
def index():
    return redirect(url_for('profile'))


@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        quan = request.form.get('quan', '').strip()
        comments = request.form.get('comments', '').strip()
        rel = request.form.get('rel', '').strip()
        accommodations = request.form.get(
            'accommodations') == "yes"  # True if checked

        # Validation
        if not name or not email or not quan or not rel:
            error = "Please fill in all required fields"
            return render_template('profileForm.html', error=error)

        try:
            new_profile = Profile(
                name=name,
                email=email,
                quan=int(quan),
                comments=comments,
                rel=rel,
                accommodations=accommodations
            )

            db.session.add(new_profile)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            error = "Writing to the database failed. Please try again: " + \
                str(e)
            return render_template('profileForm.html', error=error)

        return render_template(
            'profileSuccess.html',
            name=name,
            email=email,
            quan=quan,
            comments=comments,
            rel=rel,
            accommodations=accommodations
        )

    return render_template('profileForm.html')


@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        rating = request.form.get('rating', '').strip()
        comment_text = request.form.get('feedback', '').strip()

        if not rating:
            error = "Please provide a rating"
            return render_template('feedbackForm.html', error=error)

        return render_template(
            'feedbackSuccess.html',
            rating=rating,
            comment=comment_text
        )

    return render_template('feedbackForm.html')


@app.route('/admin/profiles', methods=["GET", "POST"])
def admin_profiles():


    if request.method == "POST":
        name_filter = request.form.get('name_search')

        profiles = Profile.query.filter_by(name=name_filter).all()

        return render_template('admin_profiles.html', profiles=profiles, name_filter=name_filter)
    else:
        profiles = Profile.query.all()

    return render_template('admin_profiles.html', profiles=profiles)


@app.route('/admin/profiles/<name_filter>', methods=['GET', 'POST'])
def admin_profiles_josh(name_filter):

    name_filter = name_filter

    if request.method == "POST":
        name_filter = request.form.get('name_filter')

    profiles = Profile.query.filter_by(name=name_filter).all()

    return render_template('admin_profiles.html', profiles=profiles, name_filter=name_filter)