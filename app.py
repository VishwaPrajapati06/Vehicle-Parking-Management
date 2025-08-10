from flask import Flask,render_template,request,redirect,session,url_for
from flask_sqlalchemy import SQLAlchemy
from models import db, User , ParkingLot , ParkingSpot , ParkingHistory
from datetime import datetime
import matplotlib 
matplotlib.use('Agg')  
import matplotlib.pyplot as plt
import os

app=Flask(__name__)
app.secret_key="parking-management-app"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

admin_username='admin'
admin_password='1234'

with app.app_context():
    db.create_all()

@app.route('/',methods=['GET','POST'])
def default():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email == admin_username and password == admin_password:
            session['admin'] = email
            return redirect(url_for('home'))
        
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session['user_id'] = user.id
            session['user'] = user.email
            return redirect(url_for('user_home'))
        return redirect(url_for('login'))
    return render_template('login.html')
  
@app.route('/user-signup',methods=['GET','POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        pincode = request.form['pincode']
        address = request.form['address']

        if User.query.filter_by(email=email).first():
            return redirect(url_for('register'))

        user = User(email=email, password=password, pincode=pincode, address=address)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('default'))
    return render_template('register.html')

@app.route('/home',methods=['GET','POST'])
def home():
    lots = ParkingLot.query.all()
    return render_template('ahome.html',lots=lots,active_tab='home')
      
@app.route('/users')
def user():
    if 'admin' not in session:
        return redirect(url_for('login'))
    
    users = User.query.all()  
    return render_template('ausers.html', users=users,active_tab='users')

@app.route('/search',methods=['GET'])
def search():
    search_query=request.args.get('search','').strip()
    if search_query:
        results = ParkingLot.query.filter(
            (ParkingLot.location.ilike(f"%{search_query}%")) |
            (ParkingLot.address.ilike(f"%{search_query}%")) |
            (ParkingLot.pincode.ilike(f"%{search_query}%")) 
         ).all()
    else:
        results =[]
    return render_template('asearch.html',active_tab='search',lots=results, search_query=search_query)

@app.route('/summary')
def summary():
    total_users=User.query.count()
    total_spots=ParkingSpot.query.count()
    occupied_spots=ParkingSpot.query.filter_by(status='occupied').count()
    available_spots=total_spots - occupied_spots

    lots=ParkingLot.query.all()
    revenue_per_lot=[]
    lot_names=[]

    for lot in lots:
        history_records=ParkingHistory.query.filter_by(parking_lot_id=lot.id).all()
        revenue=0
        for record in history_records:
            if record.parked_in_time and record.parked_out_time:
                time_taken= record.parked_out_time - record.parked_in_time
                hours=max(1,int(time_taken.total_seconds() // 3600))
                revenue += hours * lot.price
        revenue_per_lot.append(revenue)
        lot_names.append(lot.location)
    print(revenue_per_lot)

    pie_path=os.path.join('static','charts','spot_overview.png')
    fig1,ax1=plt.subplots()
    ax1.pie([available_spots,occupied_spots], labels=['Available','Occupied'],autopct='%1.1f%%', startangle=90, colors=['Yellow', 'Orange'])
    ax1.axis('equal')
    plt.title('Spot Status Overview')
    plt.savefig(pie_path)
    plt.close()

    bar_path=os.path.join('static','charts','lot_revenue.png')
    fig2,ax2=plt.subplots()
    ax2.bar(lot_names,revenue_per_lot,color='Blue')
    plt.xlabel('Parking Lot')
    plt.ylabel('Revenue (in rupees)')
    plt.title('Revenue per Parking Lot')
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(bar_path)
    plt.close()

    return render_template('asummary.html',total_users=total_users,total_spots=total_spots,occupied_spots=occupied_spots,available_spots=available_spots,pie_chart=pie_path,bar_chart=bar_path,active_tab='summary')

@app.route('/admin-home-edit-<int:lot_id>',methods=['GET','POST'])
def edit(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    if request.method == 'POST':
        lot.location = request.form['location']
        lot.address = request.form['address']
        lot.pincode = request.form['pincode']
        lot.price = float(request.form['price'])
        new_total_spots = int(request.form['spots'])

        current_spots = ParkingSpot.query.filter_by(parking_lot_id=lot.id).order_by(ParkingSpot.spot_number).all()
        current_total = len(current_spots)

        if new_total_spots > current_total:
            for i in range(current_total + 1, new_total_spots + 1):
                new_spot = ParkingSpot(parking_lot_id=lot.id, spot_number=i)
                db.session.add(new_spot)

        elif new_total_spots < current_total:
            for spot in reversed(current_spots):
                if spot.status == 'available' and current_total > new_total_spots:
                    db.session.delete(spot)
                    current_total -= 1

        lot.spots = new_total_spots
        db.session.commit()
        return redirect(url_for('home'))
    return render_template('edit.html', lot=lot)
 
@app.route('/admin-home-new', methods=['GET'])
def show_new_lot_form():
    return render_template('new.html') 


@app.route('/admin-home-new',methods=['POST'])
def new():
    location=request.form['location']
    address=request.form['address']
    pincode=request.form['pincode']
    price=float(request.form['price'])
    spots=int(request.form['spots'])

    new_lot=ParkingLot(location=location,address=address,pincode=pincode,price=price,spots=spots)
    db.session.add(new_lot)
    db.session.commit()

    for i in range(1, spots + 1):
        spot = ParkingSpot(parking_lot_id=new_lot.id, spot_number=i)
        db.session.add(spot)
    db.session.commit()
    return redirect(url_for('home'))


@app.route('/admin-delete_parking_lot-<int:lot_id>',methods=['POST'])
def delete_parking_lot(lot_id):
    ParkingSpot.query.filter_by(parking_lot_id=lot_id).delete()
    db.session.commit()

    lot = ParkingLot.query.filter_by(id=lot_id).first()
    if lot:
        db.session.delete(lot)
        db.session.commit()
    return redirect(url_for('home'))

@app.route('/admin-home-view-<int:lot_id>')
def view_spot(lot_id):
    lot=ParkingLot.query.get_or_404(lot_id)
    spots = ParkingSpot.query.filter_by(parking_lot_id=lot_id).order_by(ParkingSpot.spot_number).all()
    return render_template('view.html', lot=lot, spots=spots)

@app.route('/admin-delete-spot-<int:spot_id>', methods=['POST'])
def delete_spot(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    if spot.status == 'occupied':
        return redirect(url_for('view_spot', lot_id=spot.parking_lot_id))
    
    lot_id=spot.parking_lot_id
    db.session.delete(spot)
    db.session.commit()

    remaining_spots = ParkingSpot.query.filter_by(parking_lot_id=lot_id).count()
    lot = ParkingLot.query.get(lot_id)
    lot.spots = remaining_spots
    db.session.commit()
    return redirect(url_for('view_spot', lot_id=spot.parking_lot_id))

@app.route('/user-home')
def user_home():
    user_id=session.get('user_id')
    lots = ParkingLot.query.all()
    available_spots = {
        lot.id:ParkingSpot.query.filter_by(parking_lot_id=lot.id, status='available').count()
        for lot in lots
    }
    recent_parkings = ParkingSpot.query.filter_by(user_id=user_id).order_by(ParkingSpot.parked_in_time.desc()).limit(5).all()
    recent_parkings_time=[]
    for spot in recent_parkings:
        if spot.parked_out_time:
            duration = spot.parked_out_time - spot.parked_in_time
            total_seconds = int(duration.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            total_time_str = f"{hours}hr {minutes}min"
        else:
            total_time_str = "Ongoing"
        recent_parkings_time.append({'spot':spot,'total_time':total_time_str})
    
    return render_template('uhome.html',lots=lots,available_spots=available_spots,recent_parkings=recent_parkings_time,active_tab='home'
    )
    

@app.route('/user-summary')
def user_summary():

    user_id=session.get('user_id')
    history = ParkingHistory.query.filter_by(user_id=user_id).order_by(ParkingHistory.parked_in_time).all()

    
    durations=[]
    labels = []

    for i, spot in enumerate(history, start=1):
        if spot.parked_out_time and spot.parked_in_time:
            duration = spot.parked_out_time - spot.parked_in_time
            hours = duration.total_seconds() / 3600  
            durations.append(round(hours, 2))
            labels.append(f'Booking {i}')

    chart_path = os.path.join('static', 'charts', f'user_summary_{user_id}.png')
    fig, ax = plt.subplots()
    ax.bar(labels, durations, color='#ff9800')
    plt.ylabel('Duration (hours)')
    plt.title('Your Parking Duration per Booking')
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()
    print("Chart saved at:", chart_path)
    print("File exists:", os.path.exists(chart_path))


    return render_template('usummary.html',active_tab='summary',user_chart=chart_path.replace('\\','/'))

@app.route('/user-home-book',methods=['GET','POST'])
def user_book():
    user_id=session.get('user_id')
    lot_id = request.args.get('lot_id')

    if not lot_id:
        return redirect(url_for('user_home'))

    spot=ParkingSpot.query.filter_by(parking_lot_id=lot_id,status='available').order_by(ParkingSpot.id).first()
    print('selected spot',spot)

    if not spot:
        return redirect(url_for('user_home'))
    
    return render_template('book.html',active_tab='home',lot_id=spot.parking_lot_id, spot=spot,user_id=user_id)

@app.route('/user-confirm_booking',methods=['POST'])
def confirm_booking():
    spot_id=request.form['spotid']
    lot_id=request.form['lotid']
    user_id=request.form['userid']
    vehical_no=request.form['vehicalnumber']
    print(f'vehical number {vehical_no}')

    spot=ParkingSpot.query.get(spot_id)
    if not spot or spot.status != 'available':
        return redirect(url_for('user_home'))
    
    spot.status='occupied'
    spot.user_id=user_id
    spot.vehical_no=vehical_no
    spot.parked_in_time=datetime.now()
    db.session.commit()
    return redirect(url_for('user_home'))



@app.route('/user-home-release', methods=['GET', 'POST'])
def user_release():
    user_id = session.get('user_id')
    spot_id = request.args.get('spot_id') or request.form.get('spotid')

    if request.method == "GET":
        if not spot_id:
            return redirect(url_for('user_home'))

        spot = ParkingSpot.query.filter_by(id=spot_id, user_id=user_id, status='occupied').first()
        if not spot:
            return redirect(url_for('user_home'))
        
        check_in = spot.parked_in_time
        check_out = datetime.now()

        return render_template(
            'release.html',
            spot=spot,
            check_in=check_in,
            check_out=check_out,
            active_tab='home'
        )

    elif request.method == "POST":
        print('post triggered')
        spot = ParkingSpot.query.get(spot_id)

        if spot and spot.user_id == user_id and spot.status == 'occupied':
            check_in=spot.parked_in_time
            check_out=datetime.now()
            vehical_no=spot.vehical_no

            history = ParkingHistory(
            user_id=spot.user_id,
            parking_lot_id=spot.parking_lot_id,
            spot_id=spot.id,
            vehical_no=vehical_no,
            parked_in_time=check_in,
            parked_out_time=check_out
            )
            db.session.add(history)
        
            spot.parked_out_time= check_out
            spot.status = 'available'
            spot.user_id=None
            spot.vehical_no = None
            spot.parked_in_time = None
            spot.parked_out_time = None
            db.session.commit()

            return render_template('release.html',spot=spot,check_in=check_in,check_out=check_out,released=True,active_tab='home')
        else:
            return redirect(url_for('user_home'))
    
if __name__=="__main__":
    app.run(debug=True)



