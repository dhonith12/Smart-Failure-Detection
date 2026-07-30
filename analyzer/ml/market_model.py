import os
import numpy as np
import joblib
from sklearn.ensemble import GradientBoostingRegressor, RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error, accuracy_score

MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')

CATEGORICAL_FEATURES = ['industry', 'business_model']
NUMERICAL_FEATURES = ['budget', 'target_market_length', 'description_length']


def _build_preprocessor():
    return ColumnTransformer(transformers=[
        ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), CATEGORICAL_FEATURES),
        ('num', StandardScaler(), NUMERICAL_FEATURES),
    ])


def train_market_model(df):
    X = df[CATEGORICAL_FEATURES + NUMERICAL_FEATURES]
    y_tam = df['tam'].values
    y_sam = df['sam'].values
    y_som = df['som'].values
    y_growth = df['growth_rate'].values

    X_train, X_test, y_tam_train, y_tam_test, y_sam_train, y_sam_test, \
        y_som_train, y_som_test, y_growth_train, y_growth_test = train_test_split(
        X, y_tam, y_sam, y_som, y_growth, test_size=0.2, random_state=42
    )

    targets = {
        'tam': (y_tam_train, y_tam_test),
        'sam': (y_sam_train, y_sam_test),
        'som': (y_som_train, y_som_test),
        'growth_rate': (y_growth_train, y_growth_test),
    }

    models = {}
    metrics = {}

    for name, (y_train, y_test) in targets.items():
        preprocessor = _build_preprocessor()
        model = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('regressor', GradientBoostingRegressor(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                min_samples_split=10,
                min_samples_leaf=5,
                random_state=42,
            )),
        ])

        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        r2 = r2_score(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)

        models[name] = model
        metrics[name] = {'r2': round(r2, 4), 'mae': round(mae, 2)}

        print(f"  {name}: R²={r2:.4f}, MAE={mae:.2f}")

    return models, metrics


def save_market_models(models):
    os.makedirs(MODELS_DIR, exist_ok=True)
    for name, model in models.items():
        path = os.path.join(MODELS_DIR, f'market_{name}.joblib')
        joblib.dump(model, path)
    return MODELS_DIR


def load_market_models():
    models = {}
    for name in ['tam', 'sam', 'som', 'growth_rate']:
        path = os.path.join(MODELS_DIR, f'market_{name}.joblib')
        if os.path.exists(path):
            models[name] = joblib.load(path)
    return models
