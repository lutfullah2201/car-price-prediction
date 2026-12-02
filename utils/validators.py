def validate_prediction_form(data, min_year=1990, max_year=2025):
    errors = {}
    required = ['brand', 'model', 'variant', 'year', 'registration_year', 'fuel_type', 'transmission', 'engine_cc', 'mileage', 'owners']
    for field in required:
        if not data.get(field):
            errors[field] = 'This field is required.'

    year = data.get('year')
    if year and (
        not year.isdigit()
        or int(year) < min_year
        or int(year) > max_year
    ):
        errors['year'] = (
            f'Enter a valid year between {min_year} and {max_year}.'
        )

    mileage = data.get('mileage')
    if mileage:
        try:
            if float(mileage) < 0:
                errors['mileage'] = 'Mileage cannot be negative.'
        except ValueError:
            errors['mileage'] = 'Enter a valid numeric mileage.'

    engine = data.get('engine_cc')
    if engine:
        try:
            if float(engine) <= 0:
                errors['engine_cc'] = 'Engine CC must be greater than zero.'
        except ValueError:
            errors['engine_cc'] = 'Enter a valid numeric engine capacity.'

    owners = data.get('owners')
    if owners and (not owners.isdigit() or int(owners) < 0):
        errors['owners'] = 'Enter a valid number of owners.'

    return errors


def validate_image_files(files):
    allowed = {'png', 'jpg', 'jpeg', 'webp'}
    errors = []
    for file in files:
        if file.filename == '':
            continue
        ext = file.filename.rsplit('.', 1)[-1].lower()
        if ext not in allowed:
            errors.append(f'{file.filename} has an unsupported format.')
    return errors
