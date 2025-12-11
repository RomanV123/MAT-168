import pyscipopt as scip

# ==============================================================================
# 1. DATA DEFINITION (Targeted Data: 40 Course Sections)
# ==============================================================================

# SET C: Course SECTIONS and their enrollment (Capacity).
# Total Course Sections: 40
COURSES = {
    # -----------------------------------------------------------
    # Courses Extracted from Provided Data (27 Sections)
    # -----------------------------------------------------------
    # MAT-108 Sections (Enrollment 35)
    "MAT-108-A": 35, "MAT-108-B": 35, "MAT-108-D": 35,
    # MAT-115A Sections (Enrollment 30)
    "MAT-115A-A": 30, "MAT-115A-B": 30,
    # MAT-127A/B/C/D Sections (Enrollment 30-35)
    "MAT-127A-A": 30, "MAT-127A-B": 30, "MAT-127B-A": 30, "MAT-127C-A": 35,
    "MAT-127A-R": 30, "MAT-127B-R": 30,
    # MAT-150A Sections (Enrollment 35)
    "MAT-150A-A": 35, "MAT-150A-B": 35,
    # MAT-135A Section (Enrollment 30)
    "MAT-135A-B": 30, "MAT-135A-R": 30, "MAT-135A-R2": 30,
    # Single Section Courses (Enrollment Varies)
    "MAT-118A": 60, "MAT-119A": 70, "MAT-128A": 70, "MAT-128C": 50, "MAT-129": 50,
    "MAT-145": 35, "MAT-147": 50, "MAT-167": 70, "MAT-168": 70, "MAT-185A": 70,
    
    # -----------------------------------------------------------
    # Additional Upper Division Courses Added to Reach Target of 40 (13 Sections)
    # -----------------------------------------------------------
    "MAT-102-A": 35, "MAT-102-B": 35,    # Applied Linear Algebra
    "MAT-116": 30,                       # Set Theory
    "MAT-133": 50,                       # Topology
    "MAT-148-A": 50, "MAT-148-B": 50,    # Partial Differential Equations
    "MAT-155": 35,                       # Game Theory
    "MAT-160-A": 35, "MAT-160-B": 35,    # Probability & Stochastics
    "MAT-189-A": 35, "MAT-189-B": 35,    # Numerical Analysis
    "MAT-190-A": 30, "MAT-190-B": 30     # Special Topics / Seminars
}

# SET R: Rooms and their capacities. Only General Assignment rooms in Wellman Hall (WH).
# Total Rooms: 31
ROOMS = {
    "WH_129": 23, "WH_235": 24, "WH_105": 25, "WH_107": 25, "WH_101": 25, "WH_103": 25,
    "WH_203": 27, "WH_27": 28, "WH_127": 29, "WH_123": 29, "WH_233": 32, "WH_229": 34,
    "WH_3": 35, "WH_5": 35, "WH_109": 35, "WH_7": 35, "WH_205": 35, "WH_25": 36,
    "WH_201": 40, "WH_207": 41, "WH_115": 56, "WH_212": 70, "WH_230": 80, "WH_202": 87,
    "WH_226": 102, "WH_216": 102, "WH_234": 104, "WH_26": 105, "WH_6": 105, "WH_126": 128,
    "WH_106": 128, "WH_219": 199
}

# SET T: Time slots and their associated penalty (w_t).
TIMES = {
    # MWF (50-minute slots)
    "MWF_800": 5, "MWF_900": 5,              # Early: < 10:00 AM
    "MWF_1000": 0, "MWF_1100": 0, "MWF_1210": 0, "MWF_1310": 0, "MWF_1410": 0, # Mid-day
    "MWF_1510": 5, "MWF_1610": 5,             # Late: > 3:00 PM

    # TTh (80-minute slots)
    "TTh_800": 5, "TTh_930": 5,              # Early
    "TTh_1100": 0, "TTh_1230": 0, "TTh_1400": 0, # Mid-day
    "TTh_1530": 5                            # Late
}

# ==============================================================================
# 2. SCIP MODEL SETUP (Code is unchanged from the corrected version)
# ==============================================================================

def solve_timetabling(objective_goal="efficient"):
    """
    Constructs and solves the ILP model for the course timetabling problem.
    """
    model = scip.Model("UCDavis_Timetabling_Project")

    # Dictionary to store the decision variables x[c, r, t]
    x = {}
    
    # ----------------------------------------------------------------------
    # 2.1. DECISION VARIABLES (x_c,r,t)
    # ----------------------------------------------------------------------
    
    # CONSTRAINT C3 ENFORCEMENT: Create x[c, r, t] variables ONLY for viable (capacity-respecting) combinations
    for c_id, c_enrollment in COURSES.items():
        for r_id, r_capacity in ROOMS.items():
            # Check Viability (c_enrollment <= r_capacity)
            if c_enrollment <= r_capacity:
                for t_id in TIMES.keys():
                    var_name = f"x_{c_id}_{r_id}_{t_id}"
                    # Variable is binary ('B')
                    x[c_id, r_id, t_id] = model.addVar(name=var_name, vtype="B")

    # ----------------------------------------------------------------------
    # 2.2. CONSTRAINTS
    # ----------------------------------------------------------------------
    
    # Constraint 1: Each Course is Scheduled Exactly Once
    for c_id in COURSES.keys():
        course_vars = []
        for r_id in ROOMS.keys():
            for t_id in TIMES.keys():
                if (c_id, r_id, t_id) in x:
                    course_vars.append(x[c_id, r_id, t_id])
        
        # Check if the course can be scheduled at all
        if not course_vars:
            print(f"Warning: Course {c_id} (Enrollment {COURSES[c_id]}) cannot fit in any available room.")
            # Skip adding the constraint if no valid assignment is possible
            continue 
            
        # Add constraint: sum(x_c,r,t) = 1
        model.addCons(scip.quicksum(course_vars) == 1, name=f"Course_Assign_{c_id}")

    # Constraint 2: Room-Time Exclusivity (No Double-Booking)
    for r_id in ROOMS.keys():
        for t_id in TIMES.keys():
            time_slot_vars = []
            for c_id in COURSES.keys():
                if (c_id, r_id, t_id) in x:
                    time_slot_vars.append(x[c_id, r_id, t_id])
            
            # Add constraint: sum(x_c,r,t) <= 1
            model.addCons(scip.quicksum(time_slot_vars) <= 1, name=f"Room_Time_Exclusivity_{r_id}_{t_id}")

    # ----------------------------------------------------------------------
    # 2.3. OBJECTIVE FUNCTION
    # ----------------------------------------------------------------------

    if objective_goal == "efficient":
        # GOAL 2: Minimize total penalty (Efficient Timetable)
        objective_expr = scip.quicksum(
            TIMES[t_id] * x[c_id, r_id, t_id] 
            for c_id, r_id, t_id in x.keys()
        )
        model.setObjective(objective_expr, "minimize")
        print("\n--- Solving for GOAL 2: Efficient Timetable (Minimize Penalty) ---")
    else:
        # GOAL 1: Feasible Timetable (A constant objective)
        model.setObjective(0, "minimize")
        print("\n--- Solving for GOAL 1: Feasible Timetable (Any valid schedule) ---")


    # ----------------------------------------------------------------------
    # 2.4. OPTIMIZATION AND RESULTS
    # ----------------------------------------------------------------------

    model.hideOutput() 
    model.optimize()

    # Check if an optimal or feasible solution was found
    status = model.getStatus()
    
    if model.getNSols() > 0 and (status == "optimal" or status == "infeasible"):
        print(f"Optimization Status: {status.upper()}")
        print(f"Objective Value (Total Penalty): {model.getObjVal()}")
        
        # Collect and print the timetable
        timetable = {}
        for c_id, r_id, t_id in x.keys():
            try:
                if model.getVal(x[c_id, r_id, t_id]) > 0.5:
                    penalty = TIMES[t_id]
                    timetable[c_id] = (r_id, t_id, penalty)
            except scip.error.SCIPError:
                pass
        
        print("\n--- Generated Timetable ---")
        print("{:<15} {:<10} {:<10} {:<8}".format("Course Section", "Room", "Time Slot", "Penalty"))
        print("-" * 48)
        
        # Sort output by room and time for visualization
        sorted_timetable = sorted(timetable.items(), key=lambda item: (item[1][0], item[1][1]))
        
        for course, (room, time, penalty) in sorted_timetable:
            print("{:<15} {:<10} {:<10} {:<8}".format(course, room, time, penalty))
        
    else:
        print(f"Optimization failed. Status: {status.upper()}")
        print("A feasible solution could not be found with the current constraints and data.")


# ==============================================================================
# 3. RUN THE MODEL FOR BOTH GOALS
# ==============================================================================

# Run 1: Feasible Timetable (Goal 1)
solve_timetabling(objective_goal="feasible")

print("\n" + "=" * 50 + "\n")

# Run 2: Efficient Timetable (Goal 2)
solve_timetabling(objective_goal="efficient")