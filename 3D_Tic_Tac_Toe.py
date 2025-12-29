import tkinter as tk
import tkinter.messagebox as messagebox
import math

# Configurations
BOARD_SIZE = 4
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 900
LAYER_SPACING = 180  # Increased for better spacing
GRID_COLOR = "#00ff00"  # Bright green color
BACKGROUND_COLOR = "black"

# Difficulty Level Definitions
DIFFICULTY = {
    "EASY": {
        "name": "Easy",
        "procedureDepth": 2,
        "description": "Procedure is 2 levels deep"
    },
    "DIFFICULT": {
        "name": "Difficult",
        "procedureDepth": 4,
        "description": "Procedure is 4 levels deep"
    },
    "INSANE": {
        "name": "Insane",
        "procedureDepth": 6,
        "description": "Procedure is 6 levels deep"
    }
}

class TicTacToe3D:
    def __init__(self, root):
        self.root = root
        self.root.title("3D Tic Tac Toe - Trapezoid Grids")
        self.root.configure(bg=BACKGROUND_COLOR)

        self.canvas = tk.Canvas(root, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, bg=BACKGROUND_COLOR, highlightthickness=0)
        self.canvas.pack()

        # Style for buttons with dark theme
        button_style = {'bg': '#333333', 'fg': '#333333', 'font': ('Arial', 10, 'bold'), 
                        'relief': tk.RAISED, 'borderwidth': 2, 'padx': 10}
        
        self.easy_button = tk.Button(root, text="Easy", command=lambda: self.start_game(DIFFICULTY["EASY"]["procedureDepth"], DIFFICULTY["EASY"]["name"]), **button_style)
        self.easy_button.place(x=10, y=10)

        self.difficult_button = tk.Button(root, text="Difficult", command=lambda: self.start_game(DIFFICULTY["DIFFICULT"]["procedureDepth"], DIFFICULTY["DIFFICULT"]["name"]), **button_style)
        self.difficult_button.place(x=80, y=10)

        self.insane_button = tk.Button(root, text="Insane", command=lambda: self.start_game(3, DIFFICULTY["INSANE"]["name"]), **button_style)
        self.insane_button.place(x=170, y=10)

        self.reset_button = tk.Button(root, text="RESET", command=self.reset_board, **button_style)
        self.reset_button.place(x=250, y=10)

        self.rules_button = tk.Button(root, text="RULES", command=self.show_rules, **button_style)
        self.rules_button.place(x=330, y=10)

        # Start message label
        self.start_message = tk.Label(root, text="Please select a difficulty level to start the game", 
                                    fg='yellow', bg=BACKGROUND_COLOR, font=("Arial", 12))
        self.start_message.place(x=10, y=50)
        
        self.difficulty_label = tk.Label(root, text="Difficulty: None", fg='white', bg=BACKGROUND_COLOR, font=("Arial", 12))
        self.difficulty_label.place(x=10, y=80)

        self.turn_canvas = tk.Canvas(root, width=100, height=40, bg=BACKGROUND_COLOR, highlightthickness=0)
        self.turn_canvas.place(x=400, y=10)

        self.depth = None
        self.board = create_board()
        self.player_turn = True
        self.game_started = False
        self.difficulty = "None"
        
        # Store grid coordinates for click detection
        self.grid_coords = []

        self.canvas.bind("<Button-1>", self.handle_click)
        self.update_turn_display()

    def start_game(self, depth, difficulty_name):
        self.depth = depth
        self.difficulty = difficulty_name
        self.reset_board()
        self.game_started = True
        self.difficulty_label.config(text=f"Difficulty: {difficulty_name} ({self.get_difficulty_description(difficulty_name)})")
        self.start_message.config(text="Game started! Make your move.")
        self.update_turn_display()
        
    def get_difficulty_description(self, difficulty_name):
        for key, value in DIFFICULTY.items():
            if value["name"] == difficulty_name:
                return value["description"]
        return ""

    def draw_board(self):
        self.canvas.delete("all")
        self.grid_coords = []
        
        # Use consistent size for all trapezoids
        base_width = 320  # Width of the bottom edge
        top_width = 240   # Width of the top edge (consistent for all layers)
        grid_height = 160  # Height (consistent for all layers)
        
        for layer in range(4):
            x_center = CANVAS_WIDTH // 2
            y_start = 120 + layer * LAYER_SPACING
            
            # Draw trapezoid grid (all same size)
            self.draw_trapezoid_grid(x_center, y_start, base_width, top_width, grid_height, layer)
            
        self.draw_moves()

    def draw_trapezoid_grid(self, x_center, y_start, base_width, top_width, height, layer):
        cell_base_width = base_width / BOARD_SIZE
        cell_top_width = top_width / BOARD_SIZE
        cell_height = height / BOARD_SIZE
        
        # Store grid coordinates for this layer
        layer_coords = []
        
        # Draw horizontal lines (more precise with linewidth adjustment)
        for i in range(BOARD_SIZE + 1):
            y = y_start + i * cell_height
            # Calculate width at this level based on perspective
            width_at_level = top_width + (base_width - top_width) * (i / BOARD_SIZE)
            width_prev_level = top_width + (base_width - top_width) * ((i - 1) / BOARD_SIZE) if i > 0 else top_width
            
            x_left = x_center - (width_at_level / 2)
            x_right = x_center + (width_at_level / 2)
            
            # Thicker lines for better visibility
            self.canvas.create_line(x_left, y, x_right, y, fill=GRID_COLOR, width=2)
            
            # Store cell coordinates for this row
            if i < BOARD_SIZE:
                row_coords = []
                for j in range(BOARD_SIZE):
                    # Calculate the four corners of each cell with precise positioning
                    cell_width_top = width_prev_level / BOARD_SIZE
                    cell_width_bottom = width_at_level / BOARD_SIZE
                    
                    x1_top = x_center - (width_prev_level / 2) + j * cell_width_top
                    x2_top = x1_top + cell_width_top
                    x1_bottom = x_center - (width_at_level / 2) + j * cell_width_bottom
                    x2_bottom = x1_bottom + cell_width_bottom
                    
                    y1 = y_start + (i * cell_height)
                    y2 = y1 + cell_height
                    
                    # Store precise corner and center coordinates
                    cell_coords = {
                        'corners': [(x1_top, y1), (x2_top, y1), (x2_bottom, y2), (x1_bottom, y2)],
                        'center': ((x1_top + x2_top + x1_bottom + x2_bottom) / 4, (y1 + y2) / 2)
                    }
                    row_coords.append(cell_coords)
                layer_coords.append(row_coords)
        
        # Draw vertical lines
        for j in range(BOARD_SIZE + 1):
            for i in range(BOARD_SIZE):
                y1 = y_start + i * cell_height
                y2 = y_start + (i + 1) * cell_height
                
                # Calculate x-positions for top and bottom of this vertical segment
                width_top = top_width + (base_width - top_width) * (i / BOARD_SIZE)
                width_bottom = top_width + (base_width - top_width) * ((i + 1) / BOARD_SIZE)
                
                cell_width_top = width_top / BOARD_SIZE
                cell_width_bottom = width_bottom / BOARD_SIZE
                
                x_top = x_center - (width_top / 2) + j * cell_width_top
                x_bottom = x_center - (width_bottom / 2) + j * cell_width_bottom
                
                self.canvas.create_line(x_top, y1, x_bottom, y2, fill=GRID_COLOR, width=2)
        
        # Store this layer's coordinates
        self.grid_coords.append(layer_coords)

    def draw_moves(self):
        for l in range(4):
            for r in range(4):
                for c in range(4):
                    mark = self.board[l][r][c]
                    if mark:
                        try:
                            # Get cell coordinates
                            cell = self.grid_coords[l][r][c]
                            center_x, center_y = cell['center']
                            corners = cell['corners']
                            
                            # Calculate radius as a fraction of cell size
                            dx = max(corners[1][0] - corners[0][0], corners[2][0] - corners[3][0])
                            dy = corners[2][1] - corners[0][1]
                            radius = min(dx, dy) * 0.4
                            
                            color = 'blue' if mark == 'X' else 'red'
                            self.canvas.create_oval(
                                center_x - radius, center_y - radius,
                                center_x + radius, center_y + radius,
                                fill=color, outline=''
                            )
                        except (IndexError, KeyError):
                            # Skip if cell coordinates aren't available
                            pass

    def handle_click(self, event):
        if not self.game_started or self.depth is None:
            return

        x, y = event.x, event.y
        for l in range(4):
            for r in range(4):
                for c in range(4):
                    try:
                        # Check if click is inside this cell
                        cell = self.grid_coords[l][r][c]
                        corners = cell['corners']
                        
                        # Simple point-in-polygon check for trapezoid
                        if self.point_in_polygon(x, y, corners) and self.board[l][r][c] is None:
                            if self.player_turn:
                                self.board[l][r][c] = 'X'
                                if check_winner(self.board, 'X'):
                                    self.draw_board()
                                    messagebox.showinfo("Game Over", "You Win!")
                                    self.game_started = False
                                    return
                                elif not moves_left(self.board):
                                    self.draw_board()
                                    messagebox.showinfo("Game Over", "It's a Draw!")
                                    self.game_started = False
                                    return
                                else:
                                    self.player_turn = False
                                    self.update_turn_display()
                                    self.draw_board()
                                    self.root.after(300, self.computer_move)
                                return  # Exit after handling the click
                    except (IndexError, KeyError):
                        # Skip if cell coordinates aren't available
                        pass

    def point_in_polygon(self, x, y, vertices):
        """Check if point (x,y) is inside a polygon defined by vertices"""
        n = len(vertices)
        inside = False
        p1x, p1y = vertices[0]
        for i in range(1, n + 1):
            p2x, p2y = vertices[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y
        return inside

    def computer_move(self):
        move = best_move(self.board, self.depth)
        if move != (-1, -1, -1):
            l, r, c = move
            self.board[l][r][c] = 'O'
            if check_winner(self.board, 'O'):
                self.draw_board()
                messagebox.showinfo("Game Over", "Computer Wins!")
                self.game_started = False
            elif not moves_left(self.board):
                self.draw_board()
                messagebox.showinfo("Game Over", "It's a Draw!")
                self.game_started = False
            else:
                self.player_turn = True
                self.draw_board()
                self.update_turn_display()

    def reset_board(self):
        self.board = create_board()
        self.player_turn = True
        if self.depth is not None:
            self.game_started = True
            self.start_message.config(text="Game reset! Make your move.")
        else:
            self.game_started = False
            self.start_message.config(text="Please select a difficulty level to start the game")
        self.draw_board()
        self.canvas.bind("<Button-1>", self.handle_click)
        self.update_turn_display()

    def show_rules(self):
        rules_text = """
Rules:
- Make 4 in a row horizontally, vertically, diagonally, or across layers!

Difficulty Levels:
- Easy: Procedure is 2 levels deep
- Difficult: Procedure is 4 levels deep
- Insane: Procedure is 6 levels deep
        """
        messagebox.showinfo("Rules", rules_text)

    def update_turn_display(self):
        self.turn_canvas.delete("all")
        if not self.game_started:
            return
        color = 'blue' if self.player_turn else 'red'
        label = "Player" if self.player_turn else "Computer"
        self.turn_canvas.create_oval(5, 5, 35, 35, fill=color, outline='')
        self.turn_canvas.create_text(70, 20, text=label, fill="white", font=("Arial", 12, "bold"))

# Game Logic

def create_board():
    return [[[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

def moves_left(board):
    return any(None in row for layer in board for row in layer)

def check_winner(board, player):
    lines = []
    for i in range(4):
        for j in range(4):
            lines += [
                [board[i][j][k] for k in range(4)],
                [board[i][k][j] for k in range(4)],
                [board[k][i][j] for k in range(4)],
            ]
    for i in range(4):
        lines += [
            [board[i][k][k] for k in range(4)],
            [board[i][k][3-k] for k in range(4)],
            [board[k][i][k] for k in range(4)],
            [board[k][i][3-k] for k in range(4)],
            [board[k][k][i] for k in range(4)],
            [board[k][3-k][i] for k in range(4)],
        ]
    lines += [
        [board[k][k][k] for k in range(4)],
        [board[k][k][3-k] for k in range(4)],
        [board[k][3-k][k] for k in range(4)],
        [board[3-k][k][k] for k in range(4)],
    ]
    return any(all(cell == player for cell in line) for line in lines)

def evaluate(board):
    if check_winner(board, 'O'):
        return 10
    elif check_winner(board, 'X'):
        return -10
    return 0

def minimax(board, depth, alpha, beta, maximizing):
    score = evaluate(board)
    if abs(score) == 10 or not moves_left(board) or depth == 0:
        return score
    if maximizing:
        best = -math.inf
        for l in range(BOARD_SIZE):
            for r in range(BOARD_SIZE):
                for c in range(BOARD_SIZE):
                    if board[l][r][c] is None:
                        board[l][r][c] = 'O'
                        best = max(best, minimax(board, depth-1, alpha, beta, False))
                        board[l][r][c] = None
                        alpha = max(alpha, best)
                        if beta <= alpha:
                            return best
        return best
    else:
        best = math.inf
        for l in range(BOARD_SIZE):
            for r in range(BOARD_SIZE):
                for c in range(BOARD_SIZE):
                    if board[l][r][c] is None:
                        board[l][r][c] = 'X'
                        best = min(best, minimax(board, depth-1, alpha, beta, True))
                        board[l][r][c] = None
                        beta = min(beta, best)
                        if beta <= alpha:
                            return best
        return best

def best_move(board, depth):
    best_val = -math.inf
    move = (-1, -1, -1)
    for l in range(BOARD_SIZE):
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if board[l][r][c] is None:
                    board[l][r][c] = 'O'
                    move_val = minimax(board, depth-1, -math.inf, math.inf, False)
                    board[l][r][c] = None
                    if move_val > best_val:
                        best_val = move_val
                        move = (l, r, c)
    return move

if __name__ == "__main__":
    root = tk.Tk()
    game = TicTacToe3D(root)
    game.draw_board()
    root.mainloop()