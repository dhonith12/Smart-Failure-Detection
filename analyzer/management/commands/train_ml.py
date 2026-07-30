import sys
import os
from django.core.management.base import BaseCommand

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))


class Command(BaseCommand):
    help = 'Train ML models for market analysis and competitor prediction'

    def add_arguments(self, parser):
        parser.add_argument(
            '--samples', type=int, default=2000,
            help='Number of synthetic training samples to generate (default: 2000)',
        )
        parser.add_argument(
            '--force', action='store_true',
            help='Force retrain even if models exist',
        )

    def handle(self, *args, **options):
        n_samples = options['samples']
        force = options['force']

        models_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'ml', 'models')
        models_dir = os.path.normpath(models_dir)

        market_model_path = os.path.join(models_dir, 'market_tam.joblib')
        if os.path.exists(market_model_path) and not force:
            self.stdout.write(self.style.WARNING(
                'Models already exist. Use --force to retrain.'
            ))
            return

        self.stdout.write(self.style.SUCCESS('=== ML Model Training ==='))
        self.stdout.write(f'Generating {n_samples} synthetic training samples...')

        from analyzer.ml.data_generator import generate_dataset, save_dataset
        records = generate_dataset(n_samples=n_samples)
        csv_path = save_dataset(records)
        self.stdout.write(self.style.SUCCESS(f'Dataset saved to {csv_path}'))

        import pandas as pd
        df = pd.read_csv(csv_path)

        self.stdout.write('\nTraining Market Analysis models...')
        from analyzer.ml.market_model import train_market_model, save_market_models
        market_models, market_metrics = train_market_model(df)
        save_market_models(market_models)
        self.stdout.write(self.style.SUCCESS('Market models saved.'))

        self.stdout.write('\nTraining Competitor Landscape models...')
        from analyzer.ml.competitor_model import train_competitor_model, save_competitor_models
        comp_models, comp_metrics = train_competitor_model(df)
        save_competitor_models(comp_models)
        self.stdout.write(self.style.SUCCESS('Competitor models saved.'))

        self.stdout.write(self.style.SUCCESS('\n=== Training Complete ==='))
        self.stdout.write(f'Models saved to: {models_dir}')

        self.stdout.write('\n--- Market Model Metrics ---')
        for name, m in market_metrics.items():
            self.stdout.write(f'  {name}: R²={m["r2"]}, MAE={m["mae"]}')

        self.stdout.write('\n--- Competitor Model Metrics ---')
        for name, m in comp_metrics.items():
            self.stdout.write(f'  {name}: R²={m["r2"]}, MAE={m["mae"]}')
