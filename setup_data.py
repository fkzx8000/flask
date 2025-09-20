from models import db, User, UserRole, AppointmentType
from app import app

def setup_initial_data():
    with app.app_context():
        db.create_all()

        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = User(
                username='admin',
                email='admin@coverdesigner.com',
                role=UserRole.BOOKKEEPER,
                phone='+1234567890'
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            print("Created admin user: admin / admin123")

        appointment_types_data = [
            {
                'name': 'Cover Design Consultation',
                'description': 'Initial consultation to discuss cover design requirements and vision',
                'duration_minutes': 30,
                'price': 50.0
            },
            {
                'name': 'Cover Design Review',
                'description': 'Review and feedback session for cover design drafts',
                'duration_minutes': 45,
                'price': 75.0
            },
            {
                'name': 'Final Cover Presentation',
                'description': 'Final presentation and delivery of completed cover design',
                'duration_minutes': 60,
                'price': 100.0
            },
            {
                'name': 'Rush Design Session',
                'description': 'Expedited cover design session for urgent projects',
                'duration_minutes': 90,
                'price': 200.0
            },
            {
                'name': 'Cover Redesign Consultation',
                'description': 'Consultation for redesigning existing covers',
                'duration_minutes': 45,
                'price': 80.0
            }
        ]

        for apt_data in appointment_types_data:
            existing_type = AppointmentType.query.filter_by(name=apt_data['name']).first()
            if not existing_type:
                appointment_type = AppointmentType(**apt_data)
                db.session.add(appointment_type)
                print(f"Created appointment type: {apt_data['name']}")

        sample_employee = User.query.filter_by(username='designer1').first()
        if not sample_employee:
            sample_employee = User(
                username='designer1',
                email='designer1@coverdesigner.com',
                role=UserRole.EMPLOYEE,
                phone='+1234567891'
            )
            sample_employee.set_password('designer123')
            db.session.add(sample_employee)
            print("Created sample employee: designer1 / designer123")

        sample_customer = User.query.filter_by(username='customer1').first()
        if not sample_customer:
            sample_customer = User(
                username='customer1',
                email='customer1@example.com',
                role=UserRole.CUSTOMER,
                phone='+1234567892'
            )
            sample_customer.set_password('customer123')
            db.session.add(sample_customer)
            print("Created sample customer: customer1 / customer123")

        db.session.commit()
        print("Initial data setup completed!")

if __name__ == '__main__':
    setup_initial_data()