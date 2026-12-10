
from datetime import date
from app import create_app, db
from app.models import (
    Employee,
    Brand,
    Process,
    Pod,
    OperatingRule,
    PublicHoliday,
    LeaveRequest,
    CompOff
)

app = create_app()

with app.app_context():

    # Create tables if they do not already exist.
    # IMPORTANT: Do not use db.drop_all() here.
    db.create_all()

    # -------------------------------
    # 1. PROCESSES
    # -------------------------------

    processes = [
        Process(name=n, code=c, description=d)
        for n, c, d in [
            ('Customer Support', 'CS', 'Customer queries and support'),
            ('Abandoned Cart Conversions', 'ACC', 'Cart recovery operations'),
            ('Retention', 'RET', 'Customer retention'),
            ('Non-Delivery Report', 'NDR', 'Delivery exception management'),
            ('Returns & Refunds', 'RR', 'Returns operations')
        ]
    ]

    db.session.add_all(processes)
    db.session.flush()

    # -------------------------------
    # 2. PODS
    # -------------------------------

    pods = [
        Pod(name=f'Pod {x}', lead_name=lead)
        for x, lead in zip(
            'ABCD',
            ['Aarav Mehta', 'Diya Shah', 'Kabir Rao', 'Anaya Desai']
        )
    ]

    db.session.add_all(pods)
    db.session.flush()

    # -------------------------------
    # 3. BRANDS
    # -------------------------------

    brands = [
        Brand(name=n)
        for n in [
            'Aster Home',
            'BluePeak',
            'Cedar & Co',
            'Dawn Living',
            'EverPure',
            'Fable Foods',
            'GlowNest',
            'Harbor Wear',
            'Indigo Kitchen',
            'Juniper Kids',
            'Kite Outdoors',
            'Luma Skin',
            'Mosaic Tech',
            'Nova Wellness',
            'Orchid Living'
        ]
    ]

    db.session.add_all(brands)
    db.session.flush()

    # -------------------------------
    # 4. EMPLOYEES
    # -------------------------------

    names = [
        'Aarav', 'Aditi', 'Advait', 'Anaya', 'Arjun',
        'Avni', 'Dev', 'Diya', 'Ishaan', 'Ira',
        'Kabir', 'Kiara', 'Krish', 'Mira', 'Neel',
        'Nisha', 'Om', 'Pari', 'Pranav', 'Rhea',
        'Rohan', 'Saanvi', 'Sameer', 'Sara', 'Shaurya',
        'Tara', 'Ved', 'Vihaan', 'Yash', 'Zoya'
    ]

    surnames = [
        'Shah', 'Patel', 'Mehta', 'Rao', 'Desai',
        'Kulkarni', 'Joshi', 'Nair', 'Kapoor', 'Iyer'
    ]

    employees = []

    for i, n in enumerate(names):

        employee = Employee(
            employee_code=f'DS{i + 1:03}',
            name=f'{n} {surnames[i % len(surnames)]}',
            email=f'{n.lower()}{i + 1}@datastraw.demo',
            pod_id=pods[i % 4].id,
            weekly_off=[
                'Sunday', 'Monday', 'Tuesday', 'Wednesday',
                'Thursday', 'Friday', 'Saturday'
            ][i % 7],
            preferred_off=['Sunday', 'Saturday', 'Monday'][i % 3]
        )

        employees.append(employee)

    db.session.add_all(employees)
    db.session.flush()

    # -------------------------------
    # 5. BRAND AND PROCESS ASSIGNMENTS
    # -------------------------------

    # First 12 employees are assigned to the first 12 brands.
    for i in range(12):

        employee = employees[i]
        brand = brands[i]

        employee.brands.append(brand)

        for process in processes:
            employee.processes.append(process)

    # Assign remaining employees to the remaining brands.
    for bi, brand in enumerate(brands[12:]):

        pool = employees[
            12 + bi * 6 : 18 + bi * 6
        ]

        for j, employee in enumerate(pool):

            employee.brands.append(brand)

            primary_process = processes[j % 4]
            employee.processes.append(primary_process)

            if j in (0, 3) and processes[0] not in employee.processes:
                employee.processes.append(processes[0])

            if j == 5:
                employee.processes.append(processes[4])

    db.session.flush()

    # -------------------------------
    # 6. OPERATING RULES
    # -------------------------------

    for brand in brands:

        assigned = [
            employee
            for employee in employees
            if brand in employee.brands
        ]

        for process in processes:

            eligible = [
                employee
                for employee in assigned
                if process in employee.processes
            ]

            if eligible:

                db.session.add(
                    OperatingRule(
                        brand_id=brand.id,
                        process_id=process.id,

                        calendar=(
                            'SUNDAYS_AND_HOLIDAYS_OFF'
                            if brand.id % 3 == 0
                            else (
                                'NO_PUBLIC_HOLIDAYS'
                                if brand.id % 3 == 1
                                else 'ALL_DAYS'
                            )
                        ),

                        min_staff=(
                            2
                            if brand.id >= 13 and process == processes[0]
                            else 1
                        ),

                        weekdays='0,1,2,3,4,5,6',

                        shift_start=[
                            '09:00', '11:00', '13:00',
                            '15:00', '17:00'
                        ][processes.index(process)],

                        shift_end=[
                            '11:00', '13:00', '15:00',
                            '17:00', '19:00'
                        ][processes.index(process)]
                    )
                )

    # -------------------------------
    # 7. PUBLIC HOLIDAYS
    # -------------------------------

    holidays = [
        (date(2026, 11, 8), 'Regional Holiday'),
        (date(2026, 11, 14), 'Children’s Day'),
        (date(2026, 11, 24), 'Operations Holiday')
    ]

    for holiday_date, holiday_name in holidays:

        db.session.add(
            PublicHoliday(
                day=holiday_date,
                name=holiday_name
            )
        )

    # -------------------------------
    # 8. LEAVE REQUESTS
    # -------------------------------

    db.session.add(
        LeaveRequest(
            employee_id=employees[2].id,
            start_date=date(2026, 11, 12),
            end_date=date(2026, 11, 14),
            status='APPROVED',
            leave_type='PLANNED'
        )
    )

    db.session.add(
        LeaveRequest(
            employee_id=employees[19].id,
            start_date=date(2026, 11, 20),
            end_date=date(2026, 11, 21),
            status='PENDING',
            leave_type='PLANNED'
        )
    )

    # -------------------------------
    # 9. COMP-OFF
    # -------------------------------

    db.session.add(
        CompOff(
            employee_id=employees[6].id,
            day=date(2026, 11, 18),
            status='APPROVED'
        )
    )

    # -------------------------------
    # 10. COMMIT DATA
    # -------------------------------

    db.session.commit()

    print('Database seeding completed successfully!')
    print(f'Employees: {len(employees)}')
    print(f'Brands: {len(brands)}')
    print(f'Processes: {len(processes)}')
    print(f'Pods: {len(pods)}')
    print(f'Operating Rules: {OperatingRule.query.count()}')
    print(f'Public Holidays: {PublicHoliday.query.count()}')
    print(f'Leave Requests: {LeaveRequest.query.count()}')
    print(f'Comp-Offs: {CompOff.query.count()}')
