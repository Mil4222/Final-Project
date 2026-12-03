import pandas as pd
import streamlit as st
import statsmodels.formula.api as smf
from pathlib import Path
import numpy as np


# run page: streamlit run "app/regression.py"

# idea: since some variables have no within country change over the years (area, distance form equator,..)
# make two separate models: 
# - cross-sectional: many countries, one selected year -> choose controls, SE (classic, robust) and year, maybe continent
# - panel: repeated observations of countries across years -> choose controls, SE (classic, robust, clustered by country), FE (year, country)
# For now i would just allow preset questions, not complete freedom for the user
# still allow some freedom with control choices and Se methods
# important: choose questions that make sense 

# set path
project_root = Path(__file__).resolve().parents[1]
data_path = project_root / "data" / "data_clean_final" / "final_clean.csv"

# import data
@st.cache_data
def load_data(path):
    df = pd.read_csv(path, keep_default_na=False, na_values=[""])
    return df

df = load_data(data_path)

# cache panel regression estimator because server host is too slow 
# consrvative limit of 32 different stored results
@st.cache_data(max_entries=32)
def fit_regression(formula, model_data, se_choice):
    if se_choice == "Classical":
        model = smf.ols(formula=formula, data=model_data).fit()
    elif se_choice == "Robust (HC1)":
        model = smf.ols(formula=formula, data=model_data).fit(cov_type="HC1")
    else:
        model = smf.ols(formula=formula, data=model_data).fit(cov_type="cluster", cov_kwds={"groups": model_data["country"]})
    return model

# restrict to 1990–2023 because of too many missing variables
df = df[df["year"].between(1990, 2023)].copy()

st.set_page_config(layout="wide")

# style for setting container
st.markdown(
    """
    <style>
    .st-key-setting_card_cross {
        background-color: #FFFDF7;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.06);
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <style>
    .st-key-setting_card_panel {
        background-color: #FFFDF7;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.06);
    }
    </style>
    """,
    unsafe_allow_html=True
)

# rename pollution because it causes problems in the mddel
df = df.rename(columns={"pm2.5_pollution": "pm25_pollution"})

# create log variables (i checked -> no zeros and negative)
df["log_constant_gdp_capita"] = np.log(df["constant_gdp_capita"])
df["log_area_sq_km"] = np.log(df["area_sq_km"])
df["log_population"] = np.log(df["population"])
df["log_pop_density"] = np.log(df["pop_density"])

# log_columns = ["log_constant_gdp_capita", "log_area_sq_km", "log_population", "log_pop_density"]
# print(df[log_columns].isin([np.inf, -np.inf]).sum())

# possible variables cross
cross_vars = {
    "log_constant_gdp_capita": "Log GDP per capita (constant 2015 $US)",
    "distance_equator": "Distance from the equator",
    "hdi": "Human Development Index (HDI)",
    "urban_pop_perc": "Urban population (%)",
    "log_population": "Log of total population",
    "pm25_pollution": "PM2.5 air pollution (µg/m³)",
    "log_pop_density": "Log population density (people per km²)",
    "forest_ratio": "Forest coverage (% of land area)",
    "median_age": "Median age (years)",
    "secondary_edu_years": "Secondary education (years)",
    "life_expectancy": "Life expectancy (years)",
    "unemployment_rate": "Unemployment rate (%)",
    "log_area_sq_km": "Log area (km²)",
    "mean_edu_year": "Average years of schooling among adults",
    "continent": "Continent"
}

# possible variables panel
panel_vars = {
    "log_constant_gdp_capita": "Log GDP per capita (constant 2015 $US)",
    "hdi": "Human Development Index (HDI)",
    "urban_pop_perc": "Urban population (%)",
    "log_population": "Log of total population",
    "pm25_pollution": "PM2.5 air pollution (µg/m³)",
    "log_pop_density": "Log population density (people per km²)",
    "forest_ratio": "Forest coverage (% of land area)",
    "median_age": "Median age (years)",
    "secondary_edu_years": "Secondary education (years)",
    "life_expectancy": "Life expectancy (years)",
    "unemployment_rate": "Unemployment rate (%)",
    "mean_edu_year": "Average years of schooling among adults"
}

# i need normal names for the interpretation card
interpret_names = {
    "hdi": "HDI",
    "distance_equator": "distance from the equator",
    "urban_pop_perc": "urban population share",
    "pm25_pollution": "PM2.5 pollution",
    "life_expectancy": "life expectancy",
    "median_age": "median age",
    "log_constant_gdp_capita": "GDP per capita",
    "log_area_sq_km": "area",
    "log_pop_density": "population density",
    "unemployment_rate": "unemployment rate",
    "mean_edu_year": "average years of schooling",
    "forest_ratio": "forest coverage",
    "continent": "Continent"
}

# i also need normal units names for the interpretation
units = {
    "distance_equator": "degree",
    "urban_pop_perc": "percentage point",
    "pm25_pollution": "µg/m³",
    "life_expectancy": "year",
    "mean_edu_year": "year",
    "median_age": "year",
    "unemployment_rate": "percentage point",
    "forest_ratio": "percentage point"
}

outcome_units = {
    "hdi": "HDI points",
    "pm25_pollution": "µg/m³",
    "median_age": "years",
    "life_expectancy": "years",
    "unemployment_rate": "percentage point",
    "log_constant_gdp_capita": "%"

}

# possible questions (start with 5 for each model) 
# i decided to add specific controls for each question (now just placeholder)
# cross: use more geo variables that don't change over time (or change little)
# still some doubts about controls!! 
# would be nice to add a continent control for geographic questions (only for cross -> it's time invariant)
cross_questions = {
    "Is distance from the equator associated with HDI across countries?": {"y": "hdi", "x": "distance_equator", "controls": ["log_population", "log_area_sq_km", "continent"]},
    "Is distance from the equator associated with median age across countries?": {"y": "median_age", "x": "distance_equator", "controls": ["log_area_sq_km", "log_population", "continent", "log_constant_gdp_capita"]},
    "Is forest coverage associated with air pollution across countries?": {"y": "pm25_pollution", "x": "forest_ratio", "controls": ["urban_pop_perc", "log_population", "continent", "log_constant_gdp_capita"]},
    "Is air pollution associated with life expectancy across countries?": {"y": "life_expectancy", "x": "pm25_pollution", "controls": ["log_constant_gdp_capita", "urban_pop_perc", "mean_edu_year", "continent"]},
    "Is population density related to GDP per capita across countries?": {"y": "log_constant_gdp_capita", "x": "log_pop_density", "controls": ["urban_pop_perc", "continent", "distance_equator"]}
}

panel_questions = {
    "Is GDP per capita associated with life expectancy over time?": {"y": "life_expectancy", "x": "log_constant_gdp_capita", "controls": ["urban_pop_perc", "pm25_pollution", "mean_edu_year"]},
    "Is urbanization associated with HDI over time?": {"y": "hdi", "x": "urban_pop_perc", "controls": ["pm25_pollution", "log_population"]},
    "Is pollution associated with life expectancy over time?": {"y": "life_expectancy", "x": "pm25_pollution","controls": ["log_constant_gdp_capita", "urban_pop_perc", "mean_edu_year"]},
    "Is education associated with GDP per capita over time?": {"y": "log_constant_gdp_capita", "x": "mean_edu_year", "controls": ["log_population", "urban_pop_perc"]},
    "Is urbanization associated with unemployment over time?": {"y": "unemployment_rate", "x": "urban_pop_perc", "controls": ["log_population"]}
}

print(df.duplicated(subset=["iso3", "year"]).sum())

# title
with st.container(border=False):
    st.title("Regression explorer")
    st.caption("Experiment with different regression models and discover how associations change across specifications")

# model choice (cross-sectional/panel) add required if the model somehow is none just to be sure
model_choice = st.segmented_control(
    "Regression model type", 
    options=["Cross-sectional", "Panel"], 
    default="Cross-sectional",
    required=True,
    help="""
**Cross-sectional regression:** compares different countries at one point in time to see how two or more variables are related across countries

**Panel regression:** uses observations of the same countries across multiple years to study how variables are related over time

**Note:** The panel covers 1990–2023 and is unbalanced. 
some countries have missing observations in some years, so the number of observations may vary across specifications.
""")

# cross-country model
if model_choice == "Cross-sectional":
    with st.container(border=True, key="setting_card_cross"):
        st.subheader("Cross-sectional regression")

        cols = st.columns(2)
        with cols[0]:
            # choose a question
            question = st.selectbox("Choose a question", options=list(cross_questions.keys()))

        with cols[1]:
            # choose a year with a slider
            year = st.slider("Choose a year", min_value=1990, max_value=2023, value=2020)
            # filter data for year
            model_data = df[df["year"] == year].copy()  

        cols = st.columns(2)
        with cols[0]:
            # select question for controls and then display with multiselect
            question_info = cross_questions[question]
            # get x and y variable names 
            x_var = question_info["x"]
            y_var = question_info["y"]
            available_controls = question_info["controls"]
            selected_controls = st.multiselect(
                "Add controls", 
                options=available_controls, 
                format_func=lambda x: cross_vars[x], 
                default=[],
                help="""
                    Controls account for other observed characteristics that may be related to both variables.
                    They help to see if the association remains after these differences are taken into account.
                    Adding controls may change the coefficient, the sample size and the statistical significance.
                    Results remain associative, not causal.
                """)

            # keep only needed variables and drop missing observations (some countries have no observations in some years)
            needed_vars = [y_var, x_var] + selected_controls + ["country", "year"]
            model_data = model_data[needed_vars].dropna().copy()

            # stop the model if there are no observations
            if model_data.empty:
                st.warning("No observations are available for this specification.")
                st.stop()

            # stop the model if there are very few obersvations
            if len(model_data) <= 2 + len(selected_controls):
                st.warning("Not enough observations to estimate this model.")
                st.stop()

            # formula (display for now) -> change it to add controls and to add continent as a control
            formula = f"{y_var} ~ {x_var}"
            if selected_controls:
                for control in selected_controls:
                    if control == "continent":
                        formula += " + C(continent)"
                    else: 
                        formula += f" + {control}"

        with cols[1]:
            # standard error choice and run regression
            se_choice = st.radio(
                "Choose standard error method", 
                ["Classical", "Robust (HC1)"],
                index=1,
                help="""
            **Classical:** Assumes constant error variance and independent errors.
        
            **Robust (HC1):** Allows the error variance to differ across observations.
                    """)
            
        if se_choice == "Classical":
            model = smf.ols(formula=formula, data=model_data).fit()
        else:
            model = smf.ols(formula=formula, data=model_data).fit(cov_type="HC1")

        # Check the fitted model
        if model.df_resid <= 0:
            st.warning("Insufficient residual degrees of freedom.")
            st.stop()

        if model.model.rank < len(model.params):
            st.warning("The regression model is rank-deficient.")
            st.stop()

        # get regression results
        coef = model.params[x_var]
        se = model.bse[x_var]
        p_value = model.pvalues[x_var]
        r_squared = model.rsquared
        obs = int(model.nobs)

        # Check that regression results are finite
        if not np.isfinite([coef, se, p_value, r_squared]).all():
            st.warning("Regression results cannot be evaluated.")
            st.stop()

        # display regression results
        cols = st.columns(2)
        with cols[0].container(border=True):
            st.subheader("Model results:")
            st.write("**Observations:**", obs)
            st.write("**Coefficient:**", f"{coef:.3f}")
            st.write("**Standard error:**", f"{se:.4g}")
            if p_value < 0.001:
                st.write("**p-value:** < 0.001")
            else:
                st.write("**p-value:**", f"{p_value:.4g}")
            st.write("**R-squared:**", f"{r_squared:.3f}")
            st.write(f"**Formula: {formula}**")

        # prepare writte interpretation
        with cols[1].container(border=True):
            x_name = interpret_names[x_var]
            y_name = interpret_names[y_var]
            x_unit = units.get(x_var, "unit")
            y_unit = outcome_units.get(y_var, "")
            if len(selected_controls) == 0:
                controls_text = "no additional controls"
            else:
                controls_text = f"{len(selected_controls)} additional control(s)"
            x_logged = x_var.startswith("log_")
            y_logged = y_var.startswith("log_")

            st.subheader("Interpretation:")
        
            st.write("**Specification:**", f"cross-sectional OLS for {year} with {controls_text} and {se_choice.lower()} standard errors")

            if coef > 0:
                st.write("**Direction of estimate:** positive")
            elif coef < 0:
                st.write("**Direction of estimate:** negative")
            else:
                st.write("**Direction of estimate:** estimated coefficient is zero")

            if not x_logged and not y_logged: # level-level
                if coef > 0:
                    st.write("**Magnitude:**", f"a 1 {x_unit} increase in {x_name} is associated with a {coef:.3f} {y_unit} increase in {y_name}")
                elif coef < 0:
                    st.write("**Magnitude:**", f"a 1 {x_unit} increase in {x_name} is associated with a {abs(coef):.3f} {y_unit} decrease in {y_name}")
                else: 
                    st.write("**Magnitude:** no association")

            elif not x_logged and y_logged: #log-level
                percentage_change = 100 * np.expm1(coef) # exact percentage change on the exponentiated fitted log scale
                if coef > 0:
                    st.write("**Magnitude:**", f"a 1 {x_unit} increase in {x_name} is associated with a {percentage_change:.3f}% increase in {y_name}")
                elif coef < 0:
                    st.write("**Magnitude:**", f"a 1 {x_unit} increase in {x_name} is associated with a {abs(percentage_change):.3f}% decrease in {y_name}")
                else: 
                    st.write("**Magnitude:** no association")

            elif x_logged and not y_logged: #level-log
                if coef > 0:
                    st.write("**Magnitude:**", f"a 1% increase in {x_name} is associated with an approximately {coef/100:.3f} {y_unit} increase in {y_name}")
                elif coef < 0:
                    st.write("**Magnitude:**", f"a 1% increase in {x_name} is associated with an approximately {abs(coef/100):.3f} {y_unit} decrease in {y_name}")
                else: 
                    st.write("**Magnitude:** no association")

            else: # log-log
                if coef > 0:
                    st.write("**Magnitude:**", f"a 1 % increase in {x_name} is associated with an approximately {coef:.3f}% increase in {y_name}")
                elif coef < 0:
                    st.write("**Magnitude:**", f"a 1 % increase in {x_name} is associated with an approximately {abs(coef):.3f}% decrease in {y_name}")
                else: 
                    st.write("**Magnitude:** no association")

            # precisation when controls are added
            if selected_controls:
                st.caption("The interpretation holds the other included regressors constant.")

            if pd.isna(p_value):
                st.write("**Significance:** cannot be evaluated for this specification")
            elif p_value < 0.001:
                st.write("**Significance:** p < 0.001, the association is statistically significant at the 0.1% level")
            elif p_value < 0.01:
                st.write("**Significance:**", f"p = {p_value:.3f}, the association is statistically significant at the 1% level")
            elif p_value < 0.05:
                st.write("**Significance:**", f"p = {p_value:.3f}, the association is statistically significant at the 5% level")
            else: 
                st.write("**Significance:** the association is not statistically significant at the conventional levels")
        
        st.info("These coefficients are to be interpreted as associations, not causal relationships")

        
    with st.expander("Show full regression output"):
        st.write(model.summary())

# panel regression
else:
    with st.container(border=True, key="setting_card_panel"):
        st.subheader("Panel regression")
    
        cols = st.columns(2)
        with cols[0]:
            # choose a question
            question = st.selectbox("Choose a question", options=list(panel_questions.keys()))
        
        with cols[1]:
            # select question for controls and then display with multiselect
            question_info = panel_questions[question]
            # get x and y variable names 
            x_var = question_info["x"]
            y_var = question_info["y"]
            available_controls = question_info["controls"]
            selected_controls = st.multiselect(
                "Add controls", 
                options=available_controls, 
                format_func=lambda x: panel_vars[x], 
                default=[],
                help="""
                    Controls account for other observed characteristics that may be related to both variables.
                    They help to see if the association remains after these differences are taken into account.
                    Adding controls may change the coefficient, the sample size and the statistical significance.
                    Results remain associative, not causal.
                    """)

            # keep variables for regression data and remove missing 
            needed_vars = [y_var, x_var] + selected_controls + ["country", "year"]
            model_data = df[needed_vars].dropna().copy()

        # stop the model if there are no observations
        if model_data.empty:
            st.warning("No observations are available for this specification.")
            st.stop()
        
        # stop the model if there are very few obersvations
        if len(model_data) <= 2 + len(selected_controls):
            st.warning("Not enough observations to estimate this model.")
            st.stop()

        cols = st.columns(2)
        with cols[0]:
            # choose fixed effects and add explanations for FE
            fe_choice = st.radio(
                "Choose fixed effects", 
                ["Pooled OLS", "Country FE", "Year FE", "Country + Year FE"],
                help="""
            **Pooled OLS:** Uses all country-year observations without controlling for country-specific or year-specific effects.

            **Country fixed effects:** Controls for characteristics of each country that do not change over time. The coefficient is identified from changes within the same country.
            
            **Year FE:** Controls for shocks or trends that affect all countries in the same year.
            
            **Country + Year FE:** Controls for both time-invariant country characteristics and common year-specific shocks.
            """)

            # formula (display for now) -> change it to add controls and to add fixed effects
            formula = f"{y_var} ~ {x_var}"
            if selected_controls:
                formula += " + " + " + ".join(selected_controls)
            if fe_choice == "Country FE":
                formula += " + C(country)"
            elif fe_choice == "Year FE":
                formula += " + C(year)"
            elif fe_choice == "Country + Year FE":
                formula += " + C(country) + C(year)"
            # when we add controls observations can change a lot so I should display a message

        with cols[1]:
            # standard error choice and run regression and explanations
            se_choice = st.radio(
                "Choose standard error method", 
                ["Classical", "Robust (HC1)", "Clustered by country"],
                index=2,
                help="""
            **Classical:** Assumes constant error variance and independent errors.
            
            **Robust (HC1):** Allows the error variance to differ across observations.
            
            **Clustered by country:** Allows errors to be correlated within the same country over time. 
            Often appropriate for country-level panel data because repeated observations of the same 
            country may have correlated errors
            """)

        # call function to estimate regression 
        model = fit_regression(formula, model_data, se_choice)

        # Check the fitted model
        if model.df_resid <= 0:
            st.warning("Insufficient residual degrees of freedom.")
            st.stop()

        if model.model.rank < len(model.params):
            st.warning("The regression model is rank-deficient.")
            st.stop()

        # get regression results
        coef = model.params[x_var]
        se = model.bse[x_var]
        p_value = model.pvalues[x_var]
        r_squared = model.rsquared
        obs = int(model.nobs)

        # Check that regression results are finite
        if not np.isfinite([coef, se, p_value, r_squared]).all():
            st.warning("Regression results cannot be evaluated.")
            st.stop()
            
        cols = st.columns(2)
        with cols[0].container(border=True):
            st.subheader("Model results")
            st.write("**Observations:**", obs)
            st.write("**Countries:**", model_data["country"].nunique())
            st.write("**Period:**", f'{model_data["year"].min()}–{model_data["year"].max()}')
            st.write("**Coefficient:**", f"{coef:.3f}")
            st.write("**Standard error:**", f"{se:.4g}")
            if p_value < 0.001:
                st.write("**p-value:** < 0.001")
            else:
                st.write("**p-value:**", f"{p_value:.4g}")
            st.write("**Overall R-squared:**", f"{r_squared:.3f}")
            st.write(f"**Formula: {formula}**")
        
        with cols[1].container(border=True):
            x_name = interpret_names[x_var]
            y_name = interpret_names[y_var]
            x_unit = units.get(x_var, "unit")
            y_unit = outcome_units.get(y_var, "")
            if len(selected_controls) == 0:
                controls_text = "no additional controls"
            else:
                controls_text = f"{len(selected_controls)} additional control(s)"
                
            if fe_choice == "Year FE":
                fe_text = "with year fixed effects"
            elif fe_choice == "Country FE":
                fe_text = "with country fixed effects"
            elif fe_choice == "Country + Year FE":
                fe_text = "with year and country fixed effects"
            else:
                fe_text = "without fixed effects"
            x_logged = x_var.startswith("log_")
            y_logged = y_var.startswith("log_")

            st.subheader("Interpretation:")

            st.write("**Specification:**", f"panel OLS {fe_text}, {controls_text} and {se_choice.lower()} standard errors")
                
            if coef > 0:
                st.write("**Direction of estimate:** positive")
            elif coef < 0:
                st.write("**Direction of estimate:** negative")
            else:
                st.write("**Direction of estimate:** estimated coefficient is zero")
                
            if not x_logged and not y_logged:
                if coef > 0:
                    st.write("**Magnitude:**", f"a 1 {x_unit} increase in {x_name} is associated with a {coef:.3f} {y_unit} increase in {y_name}")
                elif coef < 0:
                    st.write("**Magnitude:**", f"a 1 {x_unit} increase in {x_name} is associated with a {abs(coef):.3f} {y_unit} decrease in {y_name}")
                else: 
                    st.write("**Magnitude:** no association")
                
            elif not x_logged and y_logged:
                percentage_change = 100 * np.expm1(coef) # exact percentage change on the exponentiated fitted log scale
                if coef > 0:
                    st.write("**Magnitude:**", f"a 1 {x_unit} increase in {x_name} is associated with a {percentage_change:.3f}% increase in {y_name}")
                elif coef < 0:
                    st.write("**Magnitude:**", f"a 1 {x_unit} increase in {x_name} is associated with a {abs(percentage_change):.3f}% decrease in {y_name}")
                else: 
                    st.write("**Magnitude:** no association")
                
            elif x_logged and not y_logged:
                if coef > 0:
                    st.write("**Magnitude:**", f"a 1 % increase in {x_name} is associated with an approximately {coef/100:.3f} {y_unit} increase in {y_name}")
                elif coef < 0:
                    st.write("**Magnitude:**", f"a 1 % increase in {x_name} is associated with an approximately {abs(coef/100):.3f} {y_unit} decrease in {y_name}")
                else: 
                    st.write("**Magnitude:** no association")
                
            else: # log-log
                if coef > 0:
                    st.write("**Magnitude:**", f"a 1 % increase in {x_name} is associated with an approximately {coef:.3f}% increase in {y_name}")
                elif coef < 0:
                    st.write("**Magnitude:**", f"a 1 % increase in {x_name} is associated with an approximately {abs(coef):.3f}% decrease in {y_name}")
                else: 
                    st.write("**Magnitude:** no association")

            # include also fe specification in the interpretation to be more precise
            if fe_choice == "Country FE":
                st.caption("This coefficient reflects within-country variation over time.")
            elif fe_choice == "Year FE":
                st.caption("This coefficient accounts for common year-specific effects.")
            elif fe_choice == "Country + Year FE":
                st.caption("This coefficient reflects within-country variation, accounting for common year-specific effects.")
            else:
                st.caption("This coefficient reflects both within-country and between-country variation.")

            # also for controls 
            if selected_controls:
                st.caption("Other included explanatory variables are held constant.")

            if pd.isna(p_value):
                st.write("**Significance:** cannot be evaluated for this specification")
            elif p_value < 0.001:
                st.write("**Significance:** p < 0.001, the association is statistically significant at the 0.1% level")
            elif p_value < 0.01:
                st.write("**Significance:**", f"p = {p_value:.3f}, the association is statistically significant at the 1% level")
            elif p_value < 0.05:
                st.write("**Significance:**", f"p = {p_value:.3f}, the association is statistically significant at the 5% level")
            else: 
                st.write("**Significance:** the association is not statistically significant at the conventional levels")

        st.info("These coefficients are to be interpreted as associations, not causal relationships")
                
    with st.expander("Show full regression output"):
        st.write(model.summary())

with st.expander("Disclaimer and limitations"):
    st.write("""
    - The data are observational and at country level, so the models estimate associations not causal effects.
    - The panel is unbalanced because some variables are not available for every country and/or year.
    - Adding controls can reduce the sample, so changes in coefficients may reflect both the controls and a different estimation sample.
    - Two-way fixed effects (country + year FE) absorb a lot of variation, so coefficients can shrink or lose significance when X and Y mostly move with common global trends.
    - Some regressors change slowly over time, which makes within country identification weaker in FE models.
    - In FE models the R-squared displayed includes the explanatory power of any fixed effects.
    - The specifications are intentionally simple because the purpose is educational, not to estimate a definitive structural model.
    - **Sources:** World Bank, UNDP, GeoNames
    """)
    



        
