import dash
from dash import dcc, html, Input, Output, State, dash_table
import plotly.express as px
import requests
import pandas as pd
from neo4j_utils import get_all_keywords

app = dash.Dash(__name__)


# ------------------------ INITIALIZATION ------------------------

# Widget1 api call (MySQL) --get bar chart data
response = requests.get("http://127.0.0.1:5000/most_researches_university")
data = response.json()
df = pd.DataFrame(data, columns=["university_name", "nums"])

fig1 = px.bar(
    df.sort_values("nums", ascending=True),
    x="university_name",
    y="nums",
    labels={"university_name": "University", "nums": "Number of Publications"},
)

fig1.update_layout(
    height=600,
    width=500,
    yaxis=dict(
        tickmode="array",
        tickvals=list(range(10000, 45000, 5000)),
        ticktext=[str(val) for val in range(10000, 45000, 5000)],
    ),
    hoverlabel=dict(font=dict(color="white")),
)
fig1.update_traces(
    hovertemplate="%{x}<br>Num of Publications: %{y:d}<extra></extra>",
    marker_color="#ff5f05",  # ILI-orange
)

# Widget 2: Start with empty DataFrame
empty_df2 = pd.DataFrame(columns=["title", "num_citations"])

# Widget 4: Neo4j - Keyword dropdown options
keyword_options = [
    {"label": k["name"], "value": k["name"]} for k in get_all_keywords()
]


# ------------------------ LAYOUT ------------------------

app.layout = html.Div([

    # LEFT SIDE
    # Widget 1: Bar chart of university publications
    html.Div([
        html.H2("Top 10 Universities by Research Publications"),
        dcc.Graph(id='bar-chart', figure=fig1)
    ], style={'width': '43%', 'display': 'inline-block', 'verticalAlign': 'top', 'marginLeft': '40px'}),

    # RIGHT SIDE
    html.Div([
        # Widget 2: MySQL - Publications table for selected university
        html.H2("Top 10 Publications of Selected University"),
        html.Div([
            dcc.Input(id='input-university', type='text', placeholder='Enter university name',
                      style={'width': '70%', 'font-size': '14px'}),
            html.Button('Search', id='search-button', n_clicks=0,
                        style={'marginLeft': '10px', 'font-size': '14px'}),
        ], style={'marginBottom': '20px'}),
        dash_table.DataTable(
            id='result-table',
            columns=[
                {"name": "Title", "id": "title"},
                {"name": "Number of Citations", "id": "num_citations"}
            ],
            data=empty_df2.to_dict('records'),
            style_table={'overflowX': 'auto'},
            style_cell={'textAlign': 'left', 'padding': '5px'},
            style_header={"backgroundColor": "#13294b", "fontWeight": "bold", "color": "white"},
            page_size=10,
        ),
        
        # Widget 3: MongoDB - Keyword trends
        html.Div([
            html.H2("Popular Research Keywords"),
            html.Div([
                dcc.Input(id='years-input', type='number', placeholder='Enter number of years (e.g., 10)',
                          style={'width': '300px', 'font-size': '14px'}),
                html.Button('Search', id='keywords-search-button', n_clicks=0,
                            style={'marginLeft': '10px', 'font-size': '14px'})
            ], style={'marginBottom': '20px'}),
            dash_table.DataTable(
                id='keywords-table',
                columns=[
                    {"name": "Keyword", "id": "keyword"},
                    {"name": "Total Citations", "id": "total_citations"},
                    {"name": "Count", "id": "count"}
                ],
                data=[],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'left', 'padding': '5px'},
                style_header={"backgroundColor": "#13294b", "fontWeight": "bold", "color": "white"},
                page_size=20,
            ),
        ], style={'marginTop': '40px'}),

        # Widget 4: Neo4j - Professors and publications by keyword
        html.Div([
            html.H2("Professors and Publications by Keyword"),
            html.Div([
                dcc.Dropdown(
                    id='keyword-dropdown',
                    options=keyword_options,
                    placeholder='Select a keyword',
                    style={'width': '300px'}
                ),
            ], style={'marginBottom': '20px'}),
            dash_table.DataTable(
                id='professor-publications-table',
                columns=[
                    {"name": "Professor", "id": "professor"},
                    {"name": "Publication Title", "id": "paper"}
                ],
                data=[],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'left', 'padding': '5px'},
                style_header={"backgroundColor": "#13294b", "fontWeight": "bold", "color": "white"},
                page_size=20,
            ),
        ], style={'marginTop': '40px'}),

        # Widget5: MySQL - Favorite Faculty Search
        html.Div([
            html.H2("Search Faculty"),
            html.Div([
                dcc.Input(
                    id="faculty-search-input",
                    type="text",
                    placeholder="Enter faculty name",
                    style={"width": "30%", "font-size": "14px"},
                ),
                html.Button(
                    "Search",
                    id="faculty-search-button",
                    n_clicks=0,
                    style={"marginLeft": "10px", "font-size": "14px"},
                ),
                html.Button(
                    "Add to Favorites",
                    id="add-favorite-button",
                    n_clicks=0,
                    style={"marginTop": "10px", "font-size": "14px"},
                ),
            ], style={"marginBottom": "20px"}),
            dash_table.DataTable(
                id="faculty-search-results",
                columns=[
                    {"name": "Faculty Name", "id": "faculty_name"},
                    {"name": "University Name", "id": "university_name"},
                    {"name": "Most Related Research Fields Top 3", "id": "keyword"},
                ],
                data=[],  # initially empty
                style_table={"overflowX": "auto"},
                style_cell={"textAlign": "left", "padding": "5px"},
                style_header={"backgroundColor": "#13294b", "fontWeight": "bold", "color": "white"},
                page_size=10,
            ),
        ], style={"marginTop": "40px"}),

        # Widget6: MySQL - Favorite Faculty List
        html.Div([
            html.Div([
                html.H2(
                    "Favorite Faculty",
                    style={"margin": 0, "marginBottom": "20px"},
                ),
                html.Button(
                    "Clear",
                    id="clear-favorite-faculty-button",
                    n_clicks=0,
                    style={
                        "marginLeft": "10px",
                        "fontSize": "14px",
                        "marginBottom": "15px",
                    },
                ),
            ], style={"display": "flex", "alignItems": "center"}),
            dash_table.DataTable(
                id="favorite-faculty-table",
                columns=[
                    {"name": "Faculty Name", "id": "faculty_name"},
                    {"name": "University Name", "id": "university_name"},
                ],
                data=[],  # initially empty
                style_table={"overflowX": "auto"},
                style_cell={"textAlign": "left", "padding": "5px"},
                style_header={"backgroundColor": "#13294b", "fontWeight": "bold", "color": "white"},
                page_size=10,
            ),
        ], style={"marginTop": "40px"}),

    ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'marginLeft': '4%', 'marginBottom':'4%'}),

])


# ------------------------ CALLBACKS ------------------------

# Widget2 Callback: Update publications table for selected university
@app.callback(
    Output("result-table", "data"),
    Input("search-button", "n_clicks"),
    State("input-university", "value"),
)
def update_table(n_clicks, university_name):
    if not university_name:
        return []
    response = requests.get(
        f"http://127.0.0.1:5000/top_publications?university={university_name}"
    )
    if response.status_code != 200:
        return []
    data = response.json()
    if not data:
        return []
    df2 = pd.DataFrame(data, columns=["university", "title", "num_citations"])
    return df2[["title", "num_citations"]].to_dict("records")


# Widget3 Callback: Update keyword trends
@app.callback(
    Output("keywords-table", "data"),
    Input("keywords-search-button", "n_clicks"),
    State("years-input", "value"),
)
def update_keywords_table(n_clicks, years):
    if not years:
        return []
    response = requests.get(f'http://127.0.0.1:5000/get_popular_keywords?years={years}')
    if response.status_code != 200:
        return []
    return response.json()

# Widget4 Callback: Neo4j professors/publications for selected keyword
@app.callback(
    Output('professor-publications-table', 'data'),
    Input('keyword-dropdown', 'value')
)
def update_professor_publications_table(keyword):
    if not keyword:
        return []
    response = requests.get(f'http://127.0.0.1:5000/get_professors_by_keyword?keyword={keyword}')
    if response.status_code != 200:
        return []
    return response.json()


# Widget5 Callback_1: Search faculty
@app.callback(
    [
        Output("faculty-search-results", "data"),
        Output("faculty-search-results", "selected_rows"),
    ],
    Input("faculty-search-button", "n_clicks"),
    State("faculty-search-input", "value"),
)
def search_faculty_callback(n_clicks, faculty_name):
    if not faculty_name:
        return [], []

    response = requests.get(f"http://127.0.0.1:5000/search_faculty?name={faculty_name}")
    if response.status_code != 200:
        return [], []

    results = response.json()
    return results, [0] if results else []


# Widget5 Callback_2: Add faculty to favorites
@app.callback(
    Output("favorite-faculty-table", "data"),
    Input("add-favorite-button", "n_clicks"),
    State("faculty-search-results", "data"),
)
def add_to_favorites_callback(n_clicks, search_results):
    if not n_clicks or not search_results:
        return get_favorite_faculty()

    selected_faculty = search_results[0]
    response = requests.post(
        "http://127.0.0.1:5000/add_to_favorites", json=selected_faculty
    )
    if response.status_code == 201:
        return get_favorite_faculty()

    return get_favorite_faculty()

def get_favorite_faculty():
    response = requests.get("http://127.0.0.1:5000/get_favorites")
    if response.status_code == 200:
        return response.json()
    return []


# Widget 6 Callback: Clear favorite_faculty table
@app.callback(
    Input("clear-favorite-faculty-button", "n_clicks"), prevent_initial_call=True
)
def clear_favorite_faculty_callback(n_clicks):
    if n_clicks:
        requests.post("http://127.0.0.1:5000/clear_favorites")


# ------------------------ MAIN ------------------------

if __name__ == "__main__":
    app.run(debug=True)
