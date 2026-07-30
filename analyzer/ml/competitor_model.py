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


def train_competitor_model(df):
    X = df[CATEGORICAL_FEATURES + NUMERICAL_FEATURES]
    y_count = df['n_competitors'].values
    y_funding = df['avg_competitor_funding'].values
    y_leaders = df['leader_count'].values
    y_challengers = df['challenger_count'].values

    X_train, X_test, y_count_train, y_count_test, y_funding_train, y_funding_test, \
        y_leaders_train, y_leaders_test, y_challengers_train, y_challengers_test = train_test_split(
        X, y_count, y_funding, y_leaders, y_challengers, test_size=0.2, random_state=42
    )

    models = {}
    metrics = {}

    regressor_targets = {
        'n_competitors': (y_count_train, y_count_test),
        'avg_competitor_funding': (y_funding_train, y_funding_test),
        'leader_count': (y_leaders_train, y_leaders_test),
        'challenger_count': (y_challengers_train, y_challengers_test),
    }

    for name, (y_train, y_test) in regressor_targets.items():
        preprocessor = _build_preprocessor()
        model = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('regressor', GradientBoostingRegressor(
                n_estimators=150,
                max_depth=5,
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


def save_competitor_models(models):
    os.makedirs(MODELS_DIR, exist_ok=True)
    for name, model in models.items():
        path = os.path.join(MODELS_DIR, f'competitor_{name}.joblib')
        joblib.dump(model, path)
    return MODELS_DIR


def load_competitor_models():
    models = {}
    for name in ['n_competitors', 'avg_competitor_funding', 'leader_count', 'challenger_count']:
        path = os.path.join(MODELS_DIR, f'competitor_{name}.joblib')
        if os.path.exists(path):
            models[name] = joblib.load(path)
    return models
