QuantLab — Software Requirements Specification & Technical Architecture
Document type: Software Requirements Specification (SRS) + System Architecture
Local-first development
Python + Django
PostgreSQL
Future React migration
Modular architecture
I have reviewed the uploaded QuantLab concept document. The requirements below use that document as the functional foundation, with an important architectural decision: QuantLab will be a general-purpose mathematical and computational platform, with financial analysis as its first application domain.

This distinction is important.

We should not build a trading application and put a calculator inside it. We should build reusable computational engines, then build trading and financial intelligence on top of those engines.

For example:
- The statistics engine should work with BTC returns, business revenue, scientific measurements or any numerical dataset.
- The probability engine should work with financial probabilities, experimental probabilities and other uncertainty problems.
- The regression engine should work with stock prices, sales forecasting and other datasets.
- The visualization engine should plot anything that the mathematical engines produce.
- The prediction framework should accept different models without depending on a specific asset or market.
That is the foundation I recommend.
1. Product definition
1.1 Product identity
Working name: QuantLab

Product category: Modular Quantitative Research, Mathematical Computing and Financial Intelligence Platform.

Initial operating environment: Local computer.

Primary technologies:
Layer	Technology
Backend	Python + Django
Initial frontend	Django Templates
Future frontend	React + TypeScript
Database	PostgreSQL
Numerical computation	NumPy
Data manipulation	Pandas
Scientific mathematics	SciPy
Statistics	Statsmodels
Machine learning	Scikit-learn
Forecasting	Statsmodels initially
Visualization	Plotly
Background jobs	Celery + Redis, when required
1.2 Primary objectives
The software must:
1. Collect numerical and non-numerical datasets.
2. Store and organize datasets independently of their sources.
3. Perform reusable mathematical and statistical operations.
4. Allow users to create mathematical experiments.
5. Build and execute statistical models.
6. Generate predictions and probability distributions.
7. Simulate possible future scenarios.
8. Evaluate model performance.
9. Visualize results.
10. Provide a financial analysis environment.
11. Eventually support portfolio research, strategy testing and paper trading.
12. Allow new computational domains to be added without rebuilding the existing engines.
1.3 What the first version is not
The first version will not:
- Execute real trades.
- Manage real brokerage accounts.
- Require cloud hosting.
- Require an AI provider.
- Depend on React.
- Require autonomous AI agents.
- Assume that predictions are accurate simply because a mathematical model produced them.
The initial product is a local research and computational environment.
2. Architectural principles
These principles should govern every development decision.
Principle	Requirement
Separation of concerns	Each module has a clearly defined responsibility
Engine independence	Mathematical engines cannot depend on Django models or views
Reusability	Engines accept generic numerical data
Extensibility	New engines can be added through defined interfaces
Data independence	Mathematical calculations must not depend on BTC, NVDA or other asset-specific logic
Replaceable frontend	Django Templates can later be replaced by React
Reproducibility	Every experiment must be reproducible from its inputs and configuration
Traceability	Results must identify their data and model versions
Local-first	The entire MVP must operate locally
Testability	Mathematical functions must be independently testable
Most important rule: The mathematics layer must never know that it is being used for trading.

For example:
# Correct architectural directionresult = statistics_engine.calculate(    operation="standard_deviation",    dataset=numerical_data)
The engine receives numerical data and returns a mathematical result.

It doesn't know:
- Which asset supplied the data.
- Which API collected it.
- Which dashboard requested it.
- Whether the result will be used for trading.
That separation is what will allow QuantLab to grow.
3. High-level system architecture
medium.com
The application will have seven major architectural layers.
1. Presentation Layer

Django Templates → Future React

Dashboard · Forms · Tables · Charts · Reports
2. Application Layer

Use cases and orchestration

Dataset management · Experiment execution · Forecast requests
3. Domain & Computational Layer

Independent reusable engines
Mathematics
Statistics
Probability
Linear Algebra
Numerical Methods
Optimization
Time Series
Machine Learning
4. Domain Application Layer

Financial Research · Forecasting · Portfolio · Backtesting

Uses the engines without owning their mathematics.
5. Data & Integration Layer

Data providers · CSV · Excel · Manual entry · Normalization
6. Persistence Layer

PostgreSQL · File storage · Experiment records · Results
7. Infrastructure Layer

Configuration · Logging · Testing · Background execution · Security
These are logical layers, not necessarily separate servers. Initially, everything runs in one Django project and one local environment.
4. Project module structure
I recommend a modular monolith with independent Python packages.

This gives you separation without the complexity of microservices.

The Django project will have three broad areas:
1. Core platform.
2. Reusable computational engines.
3. Application domains.
Proposed project directory
quantlab/
│
├── manage.py
├── requirements/
│   ├── base.txt
│   ├── development.txt
│   └── future.txt
│
├── config/
│   ├── __init__.py
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   └── local.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── apps/
│   │
│   ├── core/
│   ├── accounts/
│   ├── workspace/
│   ├── datasets/
│   ├── data_sources/
│   ├── experiments/
│   ├── visualization/
│   ├── reports/
│   └── audit/
│
├── engines/
│   │
│   ├── mathematics/
│   │   ├── arithmetic/
│   │   ├── algebra/
│   │   ├── calculus/
│   │   ├── numerical_methods/
│   │   ├── optimization/
│   │   └── expression_parser/
│   │
│   ├── statistics/
│   │   ├── descriptive/
│   │   ├── dispersion/
│   │   ├── correlation/
│   │   ├── regression/
│   │   ├── hypothesis_testing/
│   │   └── distributions/
│   │
│   ├── probability/
│   │   ├── distributions/
│   │   ├── conditional/
│   │   ├── bayesian/
│   │   ├── simulation/
│   │   └── sampling/
│   │
│   ├── linear_algebra/
│   │   ├── matrices/
│   │   ├── decomposition/
│   │   ├── eigen/
│   │   └── dimensionality/
│   │
│   ├── time_series/
│   │   ├── transformations/
│   │   ├── decomposition/
│   │   ├── forecasting/
│   │   └── volatility/
│   │
│   ├── machine_learning/
│   │   ├── preprocessing/
│   │   ├── supervised/
│   │   ├── unsupervised/
│   │   ├── evaluation/
│   │   └── model_registry/
│   │
│   └── simulation/
│       ├── monte_carlo/
│       ├── random_processes/
│       └── scenario_generation/
│
├── domains/
│   │
│   └── finance/
│       ├── assets/
│       ├── market_data/
│       ├── fundamentals/
│       ├── features/
│       ├── forecasting/
│       ├── risk/
│       ├── strategies/
│       ├── backtesting/
│       ├── portfolio/
│       └── decision_support/
│
├── integrations/
│   ├── market_data/
│   ├── news/
│   └── economic_data/
│
├── templates/
│   ├── base/
│   ├── components/
│   ├── dashboard/
│   ├── datasets/
│   ├── mathematics/
│   ├── statistics/
│   ├── experiments/
│   └── finance/
│
├── static/
│   ├── css/
│   ├── js/
│   ├── images/
│   └── vendor/
│
├── media/
│   ├── imports/
│   ├── datasets/
│   ├── exports/
│   └── reports/
│
├── tests/
│   ├── engines/
│   ├── apps/
│   ├── domains/
│   └── integration/
│
├── scripts/
│
├── docs/
│
└── local_data/
This is the target organization. Some packages can start small and be expanded when their functionality is implemented.
5. Independent mathematical engine architecture
Core architectural requirement
This is the most important part of the entire system.

I want the mathematical engines to be independent Python packages. Django will use them, but they must not be Django applications internally.

For example:
Django Application
       |
       v
Application Service
       |
       v
Mathematical Engine
       |
       v
NumPy / SciPy / Pandas
       |
       v
Calculation Result
The mathematical engine must be usable from:
- Django.
- A Python terminal.
- Jupyter notebooks.
- A future React application through APIs.
- Another Python project.
- A future AI agent.
- Other application domains.
5.1 Engine 1 — Mathematics Engine
Purpose: General mathematical computation.
Subsystem	Required functionality
Arithmetic	Basic operations, powers, roots, logarithms
Algebra	Equations, expressions, polynomial operations
Calculus	Differentiation, integration, derivatives
Numerical methods	Root finding, approximation, numerical integration
Optimization	Minimize, maximize, constrained optimization
Expression parser	Safe custom mathematical expressions
Matrix operations	Basic matrix-related calculations
Future extensions:
- Differential equations.
- Symbolic mathematics.
- Complex numbers.
- Numerical solvers.
- Automatic differentiation.
5.2 Engine 2 — Statistics Engine
Purpose: Statistical analysis of general datasets.
Subsystem	Required calculations
Central tendency	Mean, median, mode
Dispersion	Variance, standard deviation, range
Position	Quartiles, deciles, percentiles
Distribution shape	Skewness, kurtosis
Relationship	Covariance, Pearson, Spearman
Regression	Linear, multiple, polynomial
Hypothesis testing	t-test, z-test, chi-square
Sampling	Sampling methods and sampling distributions
Statistical inference	Confidence intervals, estimation
The statistics engine should work with any compatible numerical dataset.
5.3 Engine 3 — Probability Engine
Purpose: Probability calculations and uncertainty modelling.
Subsystem	Required functionality
Basic probability	Events, complements, unions
Conditional probability	Conditional and joint probability
Bayesian probability	Prior, likelihood, posterior
Distributions	Normal, binomial, Poisson, t-distribution
Sampling	Random sampling and resampling
Simulation	Repeated probabilistic experiments
Confidence	Probability-based uncertainty estimates
5.4 Engine 4 — Linear Algebra Engine
Purpose: Matrix and vector computation.
- Matrix creation.
- Matrix multiplication.
- Matrix inversion.
- Determinants.
- Eigenvalues.
- Eigenvectors.
- Singular Value Decomposition.
- PCA.
- Covariance matrices.
- Vector operations.
5.5 Engine 5 — Time-Series Engine
Purpose: Analysis of sequential data.
- Moving averages.
- Exponential smoothing.
- Rolling statistics.
- Time-series decomposition.
- Stationarity tests.
- Autoregressive models.
- ARIMA.
- SARIMA.
- VAR.
- GARCH.
- Kalman filtering.
This engine should accept generic time-indexed observations, not only financial prices.
5.6 Engine 6 — Optimization Engine
Purpose: Mathematical optimization and parameter search.
- Gradient-based optimization.
- Gradient descent.
- Newton methods.
- Linear programming.
- Nonlinear optimization.
- Constrained optimization.
- Parameter optimization.
- Multi-objective optimization.
5.7 Engine 7 — Simulation Engine
Purpose: Generate and study possible outcomes.
- Monte Carlo simulations.
- Random-variable generation.
- Stochastic processes.
- Bootstrap simulations.
- Scenario generation.
- Sensitivity analysis.
- Distribution sampling.
5.8 Engine 8 — Machine Learning Engine
Purpose: General-purpose predictive modelling.
Category	Models
Regression	Linear, Ridge, Lasso, Elastic Net
Classification	Logistic regression, decision trees
Ensemble	Random Forest, XGBoost, LightGBM
Clustering	K-means, Gaussian mixtures
Anomaly detection	Isolation Forest
Deep learning	PyTorch-based models, later
Model evaluation	Cross-validation, metrics, calibration
Deep learning should be a later extension, not an MVP dependency.
5.9 Shared engine interface
Every engine should follow a consistent execution convention.

I recommend a shared contract:
class EngineInterface:    def validate(self, inputs, parameters):        raise NotImplementedError    def execute(self, inputs, parameters):        raise NotImplementedError    def get_metadata(self):        raise NotImplementedError
An actual engine implementation might look like:
class DescriptiveStatisticsEngine(EngineInterface):    def validate(self, inputs, parameters):        # Validate numerical input        pass    def execute(self, inputs, parameters):        # Perform statistical calculations        pass    def get_metadata(self):        return {            "name": "descriptive_statistics",            "version": "1.0.0",            "category": "statistics"        }
This is a conceptual contract; individual operations can have specialized input and output schemas.
Standard result structure
All engines should return structured results.

For example:
{    "status": "success",    "engine": "statistics",    "operation": "descriptive_statistics",    "version": "1.0.0",    "inputs": {        "dataset_id": "dataset_001",        "column": "close"    },    "results": {        "mean": 100.5,        "median": 99.8,        "standard_deviation": 4.2,        "variance": 17.64    },    "metadata": {        "sample_size": 100,        "missing_values": 0    }}
Actual numerical results must be computed, not hardcoded.

Every engine should also have:
- Input validation.
- Error handling.
- Documentation.
- Unit tests.
- Version information.
- Execution metadata.
6. The shared data architecture
The engines need a common way to receive data.

I recommend a central Dataset Management System.

It should be independent of the financial application.
6.1 Dataset concept
A dataset is a collection of structured observations.

Examples:
Dataset	Example columns
BTC historical data	timestamp, open, high, low, close, volume
NVIDIA financials	period, revenue, earnings, debt
SpaceX events	date, event_type, outcome
Business revenue	date, revenue, expenses
Scientific experiment	sample_id, measurement, condition
All of these should be manageable through the same dataset system.
6.2 Dataset lifecycle
1. Data acquisition
   
   API / CSV / Excel / JSON / Manual entry.
2. Data validation
   
   Check types, timestamps, missing values and duplicates.
3. Data normalization
   
   Convert data into a consistent internal representation.
4. Dataset registration
   
   Create dataset metadata and source information.
5. Data transformation
   
   Generate clean and derived datasets.
6. Dataset availability
   
   Make datasets accessible to all compatible engines.
6.3 Dataset interface
I recommend an internal interface similar to:
dataset = DatasetService.get_dataset(    dataset_id="dataset_001")data = dataset.get_data(    columns=["close", "volume"])
The mathematical engine should receive the actual numerical arrays or DataFrame, not a Django model instance.

This prevents coupling between the database and mathematical computation.
6.4 Dataset types
Support the following types:
1. Numerical datasets.
2. Categorical datasets.
3. Time-series datasets.
4. Multivariate datasets.
5. Event datasets.
6. Financial OHLCV datasets.
7. Custom structured datasets.
The system should store dataset schema information, including column names, data types, units, time zones and missing-value policies.
7. Application domains
The computational engines are reusable infrastructure.

Domains are where we apply them to specific problems.

Initially, there will be one domain: Finance.

Later, you can introduce others.
QuantLab domain architecture
Shared computational engines

Mathematics · Statistics · Probability · ML · Simulation
Finance

Markets, assets, risk, portfolios, forecasting
Initial domain
Business Analytics

Sales, revenue, costs, demand forecasting
Future
Scientific Research

Experiments, measurements, probability
Future
Engineering

Numerical analysis and optimization
Future
A new domain should be able to use existing engines without modifying their implementation.
8. Finance domain requirements
This is the first application built using the shared engines.
8.1 Asset management
The system must support:
- Create assets.
- Edit assets.
- Archive assets.
- Categorize assets.
- Track symbols and identifiers.
- Assign data sources.
- Configure trading calendars.
- Associate datasets.
Initial asset categories:
- Cryptocurrency.
- Stocks.
- ETFs.
- Indices.
- Commodities.
- Forex.
- Other financial instruments.
Example initial records:
Asset	Identifier	Category
Bitcoin	BTC	Cryptocurrency
Ethereum	ETH	Cryptocurrency
NVIDIA	NVDA	Stock
Apple	AAPL	Stock
Tesla	TSLA	Stock
SpaceX	SPCX, subject to verified listing data	Stock
Note: Store verified listing status and instrument identifiers in the database rather than assuming that a ticker always represents an actively tradable asset.
8.2 Market data collection
The system should support:
- Historical prices.
- OHLCV.
- Current quotes.
- Trading volume.
- Market capitalization.
- Bid/ask data when available.
- Order-book snapshots when available.
Initial data intervals:
- 1 hour.
- 1 day.
- 1 week.
Other intervals can be added later.
8.3 Additional financial data
Later integrations should support:
- Company financial statements.
- Revenue and earnings.
- Economic indicators.
- Company announcements.
- News.
- On-chain metrics.
- Social sentiment.
- Alternative datasets.
Each source should have its own adapter, with a shared normalized output.
8.4 Feature engineering
The finance domain should create derived datasets using the shared computational engines.

Examples:
- Percentage returns.
- Log returns.
- Rolling means.
- Volatility.
- Momentum.
- RSI.
- Moving-average distances.
- Correlations.
- Lagged variables.
The feature definitions must be reusable and versioned.
8.5 Forecasting
The forecasting domain should orchestrate existing engines.

For example:
Finance Forecasting Service
          |
          v
Feature Dataset
          |
          v
Machine Learning Engine
          |
          v
Model Evaluation Engine
          |
          v
Probability Engine
          |
          v
Forecast Result
It should support:
- Statistical forecasts.
- Regression forecasts.
- Time-series forecasts.
- Monte Carlo simulations.
- Bayesian forecasts.
- Model ensembles.
- Forecast intervals.
- Forecast comparison.
8.6 Risk analysis
Include:
- Volatility.
- Maximum drawdown.
- Sharpe ratio.
- Sortino ratio.
- Value at Risk.
- Conditional Value at Risk.
- Portfolio exposure.
- Correlation risk.
- Scenario-based risk.
8.7 Backtesting
The finance domain should eventually support:
- Strategy definitions.
- Historical simulation.
- Entry and exit rules.
- Transaction costs.
- Slippage assumptions.
- Position sizing.
- Performance reports.
- Walk-forward validation.
Backtesting must remain separate from the mathematical engines.
9. Core Django applications and their responsibilities
Here is the Django-specific division.
Django app	Responsibility
core	Shared platform functionality
accounts	Users and authentication
workspace	Projects and working environments
datasets	Dataset registration and management
data_sources	External and manual data integrations
experiments	Mathematical experiment management
visualization	Charts and graph configurations
reports	Exportable research reports
audit	Execution and change history
The Finance domain will be implemented as a separate group of applications or packages.

For a clean first version, I would keep finance models and services within domains/finance/, exposing only the necessary Django integration points.
Responsibility boundaries
For example:

datasets owns:
- Dataset records.
- Dataset schemas.
- Dataset imports.
- Dataset metadata.
engines/statistics owns:
- Statistical calculations.
- Statistical algorithms.
- Statistical validation.
experiments owns:
- Experiment configuration.
- Execution requests.
- Results.
- Experiment history.
It must not duplicate the statistics algorithms.
10. Application execution architecture
Every user action should follow a predictable flow.

Let's take a simple example.

The user opens the Statistics page and selects a dataset.

They choose standard deviation.
Calculation execution workflow
1. User interface
   
   Select dataset, column and calculation.
2. Django view
   
   Receive and validate the request.
3. Application service
   
   Coordinate dataset retrieval and execution.
4. Dataset service
   
   Load and validate the selected data.
5. Statistics engine
   
   Calculate standard deviation.
6. Result service
   
   Format and save the result.
7. Django response
   
   Render the result using a Django template.
The view should not contain the mathematical formula.

Example:
def calculate_statistics(request):    result = statistics_service.execute(        dataset_id=request.POST.get("dataset_id"),        operation=request.POST.get("operation"),        column=request.POST.get("column")    )    return render(        request,        "statistics/result.html",        {"result": result}    )
The service handles the workflow. The engine handles the calculation.

This distinction must be maintained throughout the project.
11. Frontend architecture: Django Templates first, React later
This needs to be planned from the beginning.

I recommend a server-rendered Django frontend for the first release, but with API-ready application services.
Initial architecture
Django Templates

HTML · CSS · JavaScript · Plotly
Django Views / Form Handlers
Application Services
Domain Services + Engines
Future architecture
React + TypeScript
Django REST API
Same Application Services
Same Domain Services + Engines
Frontend requirements
The first version must have:
- Shared navigation.
- Dashboard layout.
- Sidebar.
- Reusable templates.
- Consistent forms.
- Tables.
- Data visualizations.
- Experiment result pages.
- Error messages.
- Loading states where necessary.
Use separate template files for each module.

Do not put everything into one large HTML file.
Future API requirements
Even before React exists, structure the application so that services can be exposed through Django REST Framework.

Example endpoints:
/api/v1/datasets/
/api/v1/experiments/
/api/v1/engines/mathematics/
/api/v1/engines/statistics/
/api/v1/engines/probability/
/api/v1/finance/assets/
/api/v1/finance/forecasts/
/api/v1/finance/backtests/
These endpoints should invoke the same application services used by the Django views.

React should never need to know how a statistical calculation is implemented internally.
12. Database architecture
The database should be divided by responsibility.

I recommend PostgreSQL as the main database from the beginning.

It is suitable for the structured records, experiments, financial data and relationships that QuantLab needs.

For a very lightweight initial prototype, SQLite is possible, but I would prefer local PostgreSQL to avoid a database migration later.
12.1 Database groups
Platform database

Users, workspaces, settings, audit records

Dataset database group

Datasets, schemas, sources, imports, observations

Experiment database group

Experiments, parameters, executions, results, versions

Finance database group

Assets, market observations, features, forecasts, risk, portfolios
These are logical groups within one PostgreSQL database initially, not four separate database servers.
12.2 Core database entities
Model	Important fields
User	id, username, email
Workspace	id, name, description
Dataset	id, name, description, type, status
DatasetVersion	dataset, version, schema
DatasetColumn	dataset version, name, data type, unit
DataSource	name, provider, configuration
DataImport	source, status, imported_at
Experiment	name, description, workspace
ExperimentRun	experiment, status, started_at, completed_at
ExperimentInput	run, dataset version, parameters
ExperimentResult	run, output, metadata
EngineRegistry	engine name, category, version
ModelDefinition	name, type, configuration
ModelVersion	model, version, parameters
ModelEvaluation	model version, evaluation metrics
Visualization	experiment result, chart type, configuration
AuditLog	user, action, timestamp
12.3 Finance-specific entities
Model	Important fields
Asset	name, symbol, category, identifiers
Exchange	name, code, timezone
InstrumentListing	asset, exchange, ticker, listing status
MarketObservation	listing, timestamp, OHLCV
FundamentalObservation	asset, metric, value, period
MarketEvent	asset, event type, date
NewsArticle	title, content reference, published_at
FeatureDefinition	name, formula, configuration
FeatureDataset	asset, definition, dataset version
Forecast	model, asset, horizon, target
ForecastResult	forecast, predicted value, interval
ForecastEvaluation	forecast, actual value, error metrics
Strategy	name, configuration
Backtest	strategy, dataset version, configuration
BacktestTrade	backtest, simulated execution data
RiskAssessment	asset or portfolio, metrics
Portfolio	name, configuration
PortfolioPosition	portfolio, asset, quantity
12.4 Important database design rules
Rule 1: Separate asset metadata from observations.

Never create a new database column every time you add an asset.

Rule 2: Version datasets.

If an imported dataset changes, existing experiments should still reference the original dataset version.

Rule 3: Store timestamps consistently.

Use timezone-aware timestamps, preferably UTC internally.

Rule 4: Store numerical precision appropriately.

For financial prices and accounting amounts, use appropriate decimal representations where exact decimal values are needed. Use numerical arrays for scientific computation.

Rule 5: Avoid storing enormous numerical arrays in ordinary JSON fields.

Store large imported datasets and generated arrays in efficient files, such as Parquet or NumPy formats, with database metadata and references.

Rule 6: Preserve source information.

Every imported observation should be traceable to its provider, import batch and source timestamp where possible.
12.5 Dataset storage strategy
I recommend a hybrid storage system.
Information	Storage
Users and configurations	PostgreSQL
Dataset metadata	PostgreSQL
Small datasets	PostgreSQL where appropriate
Large numerical datasets	Parquet
Numerical array artifacts	NumPy .npy / .npz
Experiment results	PostgreSQL + artifact files
Reports	Local filesystem
For example:
local_data/
│
├── datasets/
│   ├── crypto/
│   │   └── btc/
│   │       ├── raw/
│   │       ├── processed/
│   │       └── features/
│   │
│   ├── stocks/
│   │   └── nvda/
│   │       ├── raw/
│   │       ├── processed/
│   │       └── features/
│   │
│   └── custom/
│
├── experiments/
│   └── experiment_001/
│       ├── inputs/
│       ├── outputs/
│       └── metadata.json
│
├── models/
│
└── reports/
The database should store the artifact references and metadata, not duplicate the entire file content.
13. Experiment management system
This deserves its own module.

An experiment is not just a calculation.

It is a reproducible research operation.

For example:

Experiment: BTC statistical analysis.

Configuration:
{    "name": "BTC Statistical Analysis",    "dataset": {        "id": "dataset_001",        "version": 1    },    "engine": {        "name": "statistics",        "operation": "descriptive_statistics",        "version": "1.0.0"    },    "parameters": {        "column": "close",        "include_skewness": True,        "include_kurtosis": True    }}
The experiment system must record:
- Experiment name.
- Dataset identifier.
- Dataset version.
- Engine identifier.
- Engine version.
- Parameters.
- Execution timestamp.
- Result.
- Execution duration.
- Status.
- Errors, if any.
Experiment statuses
Status	Meaning
Draft	Not executed
Queued	Waiting to execute
Running	Currently executing
Completed	Finished successfully
Failed	Execution failed
Cancelled	User cancelled execution
Experiment comparison
Users must eventually be able to compare:
- Two mathematical formulas.
- Two statistical methods.
- Two datasets.
- Two prediction models.
- Different parameter configurations.
- Different historical periods.
This will be especially valuable for research.
14. Visualization system
Visualization must also be independent.

The mathematics engine returns results. The visualization module decides how to display them.
Required visualization types
Financial charts

Candlestick, line, area, OHLC and volume.
Statistical charts

Histogram, box plot, density curve and distribution plots.
Relationship charts

Correlation heatmaps, scatter plots and regression lines.
Forecast charts

Forecast lines, confidence intervals, fan charts and simulations.
Performance charts

Equity curves, drawdown, portfolio allocation and risk.
Visualization requirements
The visualization system must:
- Accept structured calculation results.
- Support configurable chart types.
- Support labels and units.
- Support date/time axes.
- Display multiple datasets.
- Allow exporting chart images.
- Support chart configurations saved against experiments.
- Work with Django Templates initially.
- Be usable from React later.
Plotly is a good initial choice because its Python and JavaScript ecosystems can support both frontend approaches.
15. Data-source and integration architecture
The application should not directly connect each provider to the finance models.

Use adapters.
External data providers

CoinGecko · Alpha Vantage · Finnhub · Exchange APIs
Provider adapters

One independent adapter per provider
Common data format

Normalized timestamps, prices, volumes and metadata
Dataset Management System
Available to all application domains and engines
Integration requirements
Each provider adapter must implement:
class DataProviderInterface:    def test_connection(self):        raise NotImplementedError    def get_supported_assets(self):        raise NotImplementedError    def fetch_historical_data(self, **kwargs):        raise NotImplementedError    def normalize(self, raw_data):        raise NotImplementedError
The actual interface should allow providers to declare unsupported capabilities instead of requiring every provider to implement every method.

Initial input methods:
1. CSV upload.
2. Excel upload.
3. JSON upload.
4. Manual data entry.
5. External API integration.
For local development, start with CSV and one market-data provider. Keep all provider credentials in local environment variables.
16. Non-functional requirements
These requirements define how the software should behave beyond its features.
ID	Requirement	Priority
NFR-01	Entire MVP runs locally	Critical
NFR-02	Engines operate independently of Django	Critical
NFR-03	Frontend can be replaced without changing domain logic	Critical
NFR-04	Mathematical functions have unit tests	Critical
NFR-05	Experiment inputs and outputs are reproducible	Critical
NFR-06	Failed jobs do not corrupt datasets	Critical
NFR-07	Large calculations do not unnecessarily block web requests	High
NFR-08	All important operations are logged	High
NFR-09	Database backups can be created locally	High
NFR-10	Data imports support validation and error reporting	High
NFR-11	Engines have independent versioning	High
NFR-12	The application supports future REST APIs	High
NFR-13	The system can accommodate new application domains	High
NFR-14	API keys are never stored in source code	Critical
NFR-15	Arbitrary user code is never executed through formula inputs	Critical
Performance expectations
These are initial engineering targets, not guarantees for every computer.
- Simple calculations should normally complete within seconds.
- Small dataset imports should provide immediate feedback.
- Long simulations should run as background jobs when necessary.
- Large computations should have configurable memory and execution limits.
- The UI should remain responsive during long-running jobs.
- The system should be able to process larger datasets progressively as storage and hardware permit.
Security requirements
Even as a local application:
- Use Django authentication.
- Protect forms with CSRF.
- Validate uploads.
- Limit upload sizes.
- Restrict file paths.
- Protect provider API credentials.
- Restrict formula execution.
- Avoid exposing internal exception details to the frontend.
- Keep a record of experiment execution.
- Use safe file serialization formats.
For model files, do not load untrusted pickle artifacts. Use trusted, locally generated artifacts and safer serialization formats where possible.
17. Local development and deployment architecture
The MVP should be fully usable on your own computer.
Local machine
Browser

http://127.0.0.1:8000
Django application

Views · Services · Engines · Domain applications
PostgreSQL

Structured records
Local files

Datasets and artifacts
External APIs

Optional internet connection
Background worker

Added when required
Initial environment
I recommend:
- Python 3.12 or a compatible supported Python version.
- Django 5.2 LTS.
- PostgreSQL.
- Virtual environment.
- Local filesystem storage.
- Django development server.
- Git.
Use a pinned dependency file so the environment remains reproducible.
Initial installation dependencies
Django
psycopg[binary]
django-environ

numpy
pandas
scipy
statsmodels
scikit-learn

plotly
openpyxl
pyarrow

djangorestframework
pytest
pytest-django
Some dependencies can be introduced when their modules are implemented rather than installing everything on day one.

Celery, Redis, PyTorch, XGBoost and other advanced packages should be optional development stages.
Local startup workflow
# Create project folder
mkdir quantlab
cd quantlab

# Create virtual environment
python3 -m venv venv

# Activate
source venv/bin/activate

# Install dependencies
pip install -r requirements/development.txt

# Run migrations
python manage.py migrate

# Create admin account
python manage.py createsuperuser

# Start local server
python manage.py runserver
The application should open at:

http://127.0.0.1:8000/

No cloud deployment is necessary for the first release.
18. Navigation and user interface requirements
I would organize the initial application around the following sidebar.
QUANTLAB
Local
Overview
Datasets
Mathematical Laboratory
Mathematics

Statistics

Probability

Linear Algebra

Numerical Methods

Optimization
Experiments
Visualizations
FINANCIAL INTELLIGENCE
Market Explorer
Forecasting
Scenario Simulator
Risk Analysis
Backtesting
Data Sources
Reports
Settings
Conceptual navigation structure for the initial Django interface.
The dashboard should be customizable later, but this navigation is sufficient for the first version.
19. Development phases and implementation requirements
I would divide development into eight phases.

The most important thing is that each phase should deliver a working, testable part of the platform.
Development roadmap
1. Phase 1 — Project foundation
   First implementation
   - Create Django project.
   - Configure PostgreSQL.
   - Configure settings and environment.
   - Create core applications.
   - Create base templates.
   - Set up navigation.
   - Configure logging.
   - Configure testing.
   Deliverable: Running local QuantLab application.
2. Phase 2 — Dataset management
   - Dataset models.
   - Dataset registration.
   - Dataset schema.
   - CSV import.
   - Excel import.
   - Manual data entry.
   - Data validation.
   - Dataset preview.
   - Dataset versioning.
   Deliverable: A working general-purpose dataset management system.
3. Phase 3 — Mathematical engines
   - Mathematics engine.
   - Statistics engine.
   - Probability engine.
   - Linear algebra engine.
   - Numerical methods.
   - Optimization engine.
   - Shared engine interfaces.
   - Unit tests.
   Deliverable: Independent mathematical computing library.
4. Phase 4 — Experiment system
   - Experiment creation.
   - Engine selection.
   - Dataset selection.
   - Parameter configuration.
   - Experiment execution.
   - Result storage.
   - Execution history.
   - Experiment comparison.
   Deliverable: Mathematical experiment laboratory.
5. Phase 5 — Visualization
   - Statistical plots.
   - Distribution plots.
   - Regression charts.
   - Correlation heatmaps.
   - Time-series graphs.
   - Export functionality.
   Deliverable: Interactive research and visualization interface.
6. Phase 6 — Finance domain
   - Asset management.
   - Market data providers.
   - Historical OHLCV.
   - Market data normalization.
   - Feature engineering.
   - Market explorer.
   Deliverable: Financial data research environment.
7. Phase 7 — Prediction and evaluation
   - Statistical forecasting.
   - Regression models.
   - Monte Carlo.
   - Model evaluation.
   - Forecast storage.
   - Scenario generation.
   - Walk-forward validation.
   - Risk analysis.
   Deliverable: Quantitative forecasting laboratory.
8. Phase 8 — Advanced financial intelligence
   - Model ensembles.
   - Market regime detection.
   - News analysis.
   - Backtesting.
   - Portfolio analysis.
   - Paper trading.
   - Future React migration.
   Deliverable: Expanded quantitative financial intelligence platform.
19.1 Implementation priority
Not every subsystem should be developed simultaneously.
Component	Priority
Django foundation	P0
Dataset management	P0
Mathematical engine interface	P0
Statistics engine	P0
Probability engine	P0
Mathematics engine	P0
Experiment management	P0
Visualization	P1
Linear algebra	P1
Time-series engine	P1
Finance domain	P1
Prediction engine	P1
Optimization	P2
Machine learning	P2
Advanced simulation	P2
Backtesting	P2
React migration	P3
Automated execution	P4
P0 represents the foundation. P1 and P2 extend it. P3 and P4 are later development stages.
20. Testing requirements
Testing is especially important because this platform will produce numerical results.

A visually correct dashboard with incorrect mathematics is a failed product.

I recommend four levels of testing.
A. Unit tests
Test every mathematical function independently.

Examples:
test_mean()
test_median()
test_standard_deviation()
test_variance()
test_correlation()
test_linear_regression()
test_normal_distribution()
test_bayesian_probability()
test_matrix_multiplication()
test_numerical_integration()
Use known numerical examples to verify expected outputs.
B. Engine integration tests
Test the complete process:
Dataset
   ↓
Dataset Service
   ↓
Statistics Engine
   ↓
Result Service
   ↓
Experiment Storage
C. Application tests
Test:
- Dataset upload.
- Dataset selection.
- Experiment creation.
- Experiment execution.
- Result display.
- Chart generation.
- Error handling.
D. Financial model tests
Test:
- Chronological data splitting.
- Missing observations.
- Market calendars.
- Forecast horizons.
- Look-ahead prevention.
- Prediction calibration.
- Transaction costs.
- Backtest execution assumptions.
Minimum quality requirement
No mathematical engine should be considered complete until it has:
1. Documented input requirements.
2. Documented output format.
3. Input validation.
4. Numerical correctness tests.
5. Error handling.
6. At least one example of actual execution.
21. MVP acceptance criteria
The first release should be considered complete only when the following workflow works from beginning to end.
QuantLab MVP checklist
Acceptance progress
0/17
[ ] Application starts locally using Django.
[ ] User can log in to the application.
[ ] User can create and manage datasets.
[ ] User can upload CSV and Excel files.
[ ] User can preview imported data.
[ ] User can select numerical columns.
[ ] User can perform descriptive statistical calculations.
[ ] User can perform probability calculations.
[ ] User can run regression and correlation analysis.
[ ] User can create mathematical experiments.
[ ] Experiment inputs and results are stored.
[ ] User can view previous experiments.
[ ] User can visualize results through charts.
[ ] User can export experiment results.
[ ] Mathematical engines work independently of Django views.
[ ] All initial mathematical modules have automated tests.
[ ] A sample financial dataset can be analyzed without changing the engines.
22. Architectural rules that must never be broken
I would include these in the project's ARCHITECTURE.md document.
Rule	Explanation
AR-01	Engines must not import Django models.
AR-02	Engines must not import Django views.
AR-03	Engines must not know about financial assets.
AR-04	All engine operations must have defined input/output contracts.
AR-05	Application services coordinate engine execution.
AR-06	Dataset access is handled through dataset services.
AR-07	Provider-specific logic stays inside integration adapters.
AR-08	Finance-specific rules stay inside the finance domain.
AR-09	Mathematical results must be reproducible.
AR-10	Frontend code must not contain mathematical business logic.
AR-11	Experiments must reference dataset and engine versions.
AR-12	New domains must be able to reuse existing engines.
AR-13	Long-running computations must have execution controls.
AR-14	All formula execution must use a restricted parser.
AR-15	Real trading execution must remain a separate, explicitly enabled capability.
23. Initial documentation files
Before coding, create these documentation files in the project.
docs/
│
├── README.md
│
├── PRODUCT_REQUIREMENTS.md
│
├── SOFTWARE_REQUIREMENTS.md
│
├── SYSTEM_ARCHITECTURE.md
│
├── ARCHITECTURE_RULES.md
│
├── DATABASE_DESIGN.md
│
├── DATA_ARCHITECTURE.md
│
├── ENGINE_ARCHITECTURE.md
│
├── ENGINE_INTERFACE.md
│
├── EXPERIMENT_SYSTEM.md
│
├── FINANCE_DOMAIN.md
│
├── API_SPECIFICATION.md
│
├── FRONTEND_ARCHITECTURE.md
│
├── TESTING_STRATEGY.md
│
├── DEVELOPMENT_ROADMAP.md
│
└── CHANGELOG.md
These documents will prevent the architecture from becoming inconsistent as the project grows.
24. Final architectural decision
Here is the architecture I would officially establish for QuantLab.
QUANTLAB
General-purpose Computational & Quantitative Intelligence Platform
Foundation
Django

Application framework
PostgreSQL

Persistent storage
Django Templates

Initial interface
Python

Computational foundation
Independent computational engines
Mathematics
Statistics
Probability
Linear Algebra
Time Series
Optimization
Simulation
Machine Learning
Application domains
Finance — Initial domain

Assets · Market Data · Forecasting · Risk · Backtesting
Future domains

Business Analytics · Scientific Research · Engineering · Other Quantitative Applications
Future frontend
React + TypeScript
Future execution
Background workers
Future deployment
Local → Optional cloud
My strongest recommendation
Build the platform in this order:
1. Core platform: Django, PostgreSQL, configuration, authentication and templates.
2. Dataset infrastructure: General-purpose data import, storage and processing.
3. Computational foundation: Independent mathematics, statistics and probability engines.
4. Experiment infrastructure: A reusable system for running and recording calculations.
5. Visualization: General-purpose graphing and reporting.
6. Finance: Assets, market data and financial datasets.
7. Prediction: Statistical forecasting, simulation and model evaluation.
Don't let the initial trading requirements dictate the architecture of the mathematics engines.

The finance application should be a consumer of the computational platform, not its owner.

That is the key decision that will make QuantLab expandable into something much bigger.

The next implementation artifact should be the actual project foundation: a complete Django project skeleton, application configurations, independent engine packages, database models, URL structure, settings and the first working mathematical calculation. We should implement Phase 1 and the initial Dataset/Engine interfaces before building individual prediction algorithms.