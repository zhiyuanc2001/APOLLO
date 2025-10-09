from .communication import EmailAssistant, TranslationTool, PushNotification, GetLatestMessages
from .games import GameRecommendation, PlayerStatsQuery, MultiplayerMatchmaking
from .education import CourseSearch, HomeworkChecker, ExamPractice, VocabularyTrainer
from .finance import GetStockInfo, LoanRepaymentCalculator, CurrencyConverter, InvestmentReturnCalculator, GetLoanInterestRates
from .health import HealthAdvice, ExerciseRecommendation, DailyWaterIntake, SleepDuration, SleepQualityChecker, RecipeSearch, NutritionAnalysis
from .news import SearchNews, GetTopHeadlines, GetNewsSummary
from .shopping import SearchProducts, GetTrendingProducts, CheckProductAvailability, GetProductDetails, SubwayRouteSearch

tools_dict = {
    "communication": [EmailAssistant, TranslationTool, PushNotification, GetLatestMessages],
    "games": [GameRecommendation, PlayerStatsQuery, MultiplayerMatchmaking],
    "education": [CourseSearch, HomeworkChecker, ExamPractice, VocabularyTrainer],
    "finance": [GetStockInfo, LoanRepaymentCalculator, CurrencyConverter, InvestmentReturnCalculator, GetLoanInterestRates],
    "health": [HealthAdvice, ExerciseRecommendation, DailyWaterIntake, SleepDuration, SleepQualityChecker, RecipeSearch, NutritionAnalysis],
    "news": [SearchNews, GetTopHeadlines, GetNewsSummary],
    "shopping": [SearchProducts, GetTrendingProducts, CheckProductAvailability, GetProductDetails, SubwayRouteSearch]
}

ALL_TOOLS_OTHER = [EmailAssistant, TranslationTool, PushNotification, GetLatestMessages, GameRecommendation, PlayerStatsQuery, MultiplayerMatchmaking, CourseSearch, HomeworkChecker, ExamPractice, VocabularyTrainer, GetStockInfo, LoanRepaymentCalculator, CurrencyConverter, InvestmentReturnCalculator, GetLoanInterestRates, HealthAdvice, ExerciseRecommendation, DailyWaterIntake, SleepDuration, SleepQualityChecker, RecipeSearch, NutritionAnalysis, SearchNews, GetTopHeadlines, GetNewsSummary, SearchProducts, GetTrendingProducts, CheckProductAvailability, GetProductDetails, SubwayRouteSearch]
