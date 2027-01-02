from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from database import get_players_by_club, get_club_name, get_all_clubs


app = FastAPI()
templates = Jinja2Templates(directory="templates")
@app.get("/")
def show_home(request: Request):
    return templates.TemplateResponse(request, "home.html", {"clubs": get_all_clubs()})
@app.get("/squad/{club_id}") # {club_id} is a path parameter — whatever number is in the URL gets passed into the function below
def show_squad(request: Request, club_id: int):
    club_name = get_club_name(club_id)
    players = get_players_by_club(club_id)
    positions = {"Offence": [], "Midfield": [], "Defence": [], "Goalkeeper": []}
    no_position = []  # players the API gave no position for
    for player in players:
        position = player[2] # index 2 is the position column in each row tuple
        if position in positions:
            positions[position].append(player)
        else:
            no_position.append(player)
            
    return templates.TemplateResponse(request, "squad.html", {  # request must be passed positionally in this Starlette version, not as a dict key
        "club_name": club_name,
        "positions": positions,
        "no_position": no_position
    })