import pymysql
import sys
from getpass import getpass

# --- Configuration ---
# CHANGE THIS IF NEEDED
DB_HOST = 'localhost'
DB_NAME = 'dharma_net_db'

def get_db_connection(user, password):
    """Establishes connection to MySQL."""
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            user=user,
            password=password,
            database=DB_NAME,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False 
        )
        print("\n[SUCCESS] Connected to DHARMA-Net System.")
        return connection
    except pymysql.Error as e:
        print(f"\n[ERROR] Connection failed: {e}")
        return None

# --- Retrieval Operations ---

def req_1_selection(conn):
    print("\n--- 1. Selection: Find Rakshasa Boons ---")
    query = """
    SELECT c.name, bc.description 
    FROM CHARACTERS c
    JOIN BOON_CURSE bc ON c.character_id = bc.character_id
    WHERE c.race = 'Rakshasa';
    """
    try:
        with conn.cursor() as cursor:
            cursor.execute(query)
            results = cursor.fetchall()
            if not results: print("No Rakshasa boons found.")
            for row in results:
                print(f"Character: {row['name']} | Boon: {row['description']}")
    except pymysql.Error as e: print(f"Error: {e}")

def req_2_projection(conn):
    print("\n--- 2. Projection: List Astras ---")
    char_name = input("Enter Character Name (e.g., Rama): ").strip()
    query = """
    SELECT a.aname, a.capabilities 
    FROM ASTRA a
    JOIN ASTRA_WIELDER aw ON a.astra_id = aw.astra_id
    JOIN CHARACTERS c ON aw.character_id = c.character_id
    WHERE c.name = %s;
    """
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, (char_name,))
            results = cursor.fetchall()
            if not results: print("No Astras found.")
            for row in results:
                print(f"Astra: {row['aname']} | Effect: {row['capabilities']}")
    except pymysql.Error as e: print(f"Error: {e}")

def req_3_aggregate(conn):
    print("\n--- 3. Aggregate: Kingdom Dharma Stats ---")
    query = """
    SELECT k.kname, AVG(c.dharma_score) as avg_dharma, MIN(c.dharma_score) as min_dharma
    FROM KINGDOM k
    JOIN CHARACTERS c ON k.kingdom_id = c.kingdom_id
    GROUP BY k.kname;
    """
    try:
        with conn.cursor() as cursor:
            cursor.execute(query)
            results = cursor.fetchall()
            print(f"{'Kingdom':<15} | {'Avg Score':<10} | {'Min Score':<10}")
            print("-" * 40)
            for row in results:
                print(f"{row['kname']:<15} | {float(row['avg_dharma']):<10.2f} | {row['min_dharma']:<10}")
    except pymysql.Error as e: print(f"Error: {e}")

def req_4_threat_analysis(conn):
    print("\n--- 4. Report: Threat Analysis (Joins) ---")
    target_name = input("Enter Enemy Name (e.g., Indrajit): ").strip()
    query = """
    SELECT c.name, c.status, a.aname as astra_weapon, bc.description as boon
    FROM CHARACTERS c
    LEFT JOIN ASTRA_WIELDER aw ON c.character_id = aw.character_id
    LEFT JOIN ASTRA a ON aw.astra_id = a.astra_id
    LEFT JOIN BOON_CURSE bc ON c.character_id = bc.character_id
    WHERE c.name = %s;
    """
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, (target_name,))
            results = cursor.fetchall()
            if not results: print("No intelligence found.")
            else:
                print(f"*** THREAT PROFILE: {target_name} ***")
                for row in results:
                    print(f"Status: {row['status']}")
                    print(f"Weapon: {row['astra_weapon'] or 'None'}")
                    print(f"Boon:   {row['boon'] or 'None'}")
                    print("-" * 20)
    except pymysql.Error as e: print(f"Error: {e}")

def req_5_prophecy_tracker(conn):
    print("\n--- 5. Report: Prophecy/Boon Tracker ---")
    query = """
    SELECT c.name, bc.description, c.status
    FROM BOON_CURSE bc
    JOIN CHARACTERS c ON bc.character_id = c.character_id
    WHERE c.status = 'Alive';
    """
    try:
        with conn.cursor() as cursor:
            cursor.execute(query)
            results = cursor.fetchall()
            for row in results:
                print(f"Subject: {row['name']} | Active Boon: {row['description']}")
    except pymysql.Error as e: print(f"Error: {e}")

# --- Modification Operations ---

def req_6_insert_participation(conn):
    print("\n--- 6. Insert: Add Battle Participant ---")
    char_name = input("Character Name: ").strip()
    event_id = input("Event ID (e.g., 2): ").strip()
    
    check_query = "SELECT character_id FROM CHARACTERS WHERE name = %s"
    insert_query = "INSERT INTO BATTLE_PARTICIPANT (character_id, event_id, status) VALUES (%s, %s, 'Reinforcement')"
    
    try:
        with conn.cursor() as cursor:
            cursor.execute(check_query, (char_name,))
            result = cursor.fetchone()
            if result:
                cursor.execute(insert_query, (result['character_id'], event_id))
                conn.commit()
                print(f"SUCCESS: {char_name} added to battle.")
            else:
                print("ERROR: Character not found.")
    except pymysql.Error as e:
        conn.rollback()
        print(f"Transaction Failed: {e}")

def req_7_update_status(conn):
    print("\n--- 7. Update: Sanjeevani Effect (Status) ---")
    char_name = input("Character to heal (e.g., Lakshmana): ").strip()
    query = "UPDATE CHARACTERS SET status = 'Alive' WHERE name = %s AND status != 'Deceased'"
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, (char_name,))
            conn.commit()
            if cursor.rowcount > 0: print(f"SUCCESS: {char_name} healed.")
            else: print("No changes made (Character unknown or deceased).")
    except pymysql.Error as e:
        conn.rollback()
        print(f"Update Failed: {e}")

def req_8_delete_character(conn):
    """
    Phase 1 Req 3.3: Deletion with Manual Application-Level Integrity.
    Solves the foreign key error by cleaning up dependencies first.
    """
    print("\n--- 8. Delete: Character Death ---")
    char_name = input("Character Name to delete (e.g., Indrajit): ").strip()
    
    find_query = "SELECT character_id FROM CHARACTERS WHERE name = %s"
    
    # Clean up dependent tables manually
    del_dev_atk = "DELETE FROM ASTRA_DEVELOPMENT WHERE attacker_id = %s"
    del_dev_tgt = "DELETE FROM ASTRA_DEVELOPMENT WHERE target_id = %s"
    del_part = "DELETE FROM BATTLE_PARTICIPANT WHERE character_id = %s"
    del_alias = "DELETE FROM CHARACTER_ALIAS WHERE character_id = %s"
    del_wielder = "DELETE FROM ASTRA_WIELDER WHERE character_id = %s"
    
    del_char = "DELETE FROM CHARACTERS WHERE character_id = %s"
    
    try:
        with conn.cursor() as cursor:
            cursor.execute(find_query, (char_name,))
            result = cursor.fetchone()
            if not result:
                print(f"Character '{char_name}' not found.")
                return
            
            char_id = result['character_id']

            cursor.execute(del_dev_atk, (char_id,))
            cursor.execute(del_dev_tgt, (char_id,))
            cursor.execute(del_part, (char_id,))
            cursor.execute(del_alias, (char_id,))
            cursor.execute(del_wielder, (char_id,))
            cursor.execute(del_char, (char_id,))
            
            conn.commit()
            print(f"SUCCESS: {char_name} and all records deleted.")
    except pymysql.Error as e:
        conn.rollback()
        print(f"Deletion Failed: {e}")

def req_9_list_all(conn):
    print("\n--- 9. List All Characters ---")
    query = "SELECT character_id, name, race, status FROM CHARACTERS;"
    try:
        with conn.cursor() as cursor:
            cursor.execute(query)
            results = cursor.fetchall()
            print(f"{'ID':<5} | {'Name':<15} | {'Race':<10} | {'Status':<10}")
            print("-" * 45)
            for row in results:
                print(f"{row['character_id']:<5} | {row['name']:<15} | {row['race']:<10} | {row['status']:<10}")
    except pymysql.Error as e: print(f"Error: {e}")

def req_10_add_character(conn):
    print("\n--- 10. Insert: Create New Character ---")
    
    # 1. Gather Basic Info
    name = input("Enter Name: ").strip()
    if not name:
        print("Error: Name is required.")
        return

    print("Races: Deva, Human, Rakshasa, Vanara, Rishi")
    race = input("Enter Race: ").strip()
    
    # 2. Handle Optional IDs (Empty input -> None/NULL)
    k_input = input("Enter Kingdom ID (Press Enter to skip): ").strip()
    kingdom_id = int(k_input) if k_input.isdigit() else None

    l_input = input("Enter Lineage ID (Press Enter to skip): ").strip()
    lineage_id = int(l_input) if l_input.isdigit() else None

    # 3. Handle Special Abilities
    special_ability = input("Special Ability (for Vanaras, else Enter): ").strip() or None
    
    shape_input = input("Shapeshifter? (Y/N): ").strip().upper()
    shapeshifting = True if shape_input == 'Y' else None

    # 4. Construct Query
    query = """
        INSERT INTO CHARACTERS 
        (name, race, kingdom_id, lineage_id, special_ability, shapeshifting_ability, status, dharma_score)
        VALUES (%s, %s, %s, %s, %s, %s, 'Alive', 50)
    """

    try:
        with conn.cursor() as cursor:
            cursor.execute(query, (name, race, kingdom_id, lineage_id, special_ability, shapeshifting))
            conn.commit()
            print(f"SUCCESS: Character '{name}' created!")
    except pymysql.Error as e:
        conn.rollback()
        print(f"Insert Failed: {e}")

# --- Main Interface ---

def main():
    print("=== DHARMA-Net: Ramayana Database Interface ===")
    user = input("MySQL Username: ").strip()
    password = getpass("MySQL Password: ")
    
    conn = get_db_connection(user, password)
    if not conn: sys.exit(1)

    while True:
        print("\n========== MAIN MENU ==========")
        print("1. Find Rakshasa Boons (SELECT)")
        print("2. List Character Astras (PROJECTION)")
        print("3. Kingdom Dharma Stats (AGGREGATE)")
        print("4. Threat Analysis Report (JOIN)")
        print("5. Prophecy Tracker (JOIN)")
        print("6. Add Battle Participant (INSERT)")
        print("7. Heal Character (UPDATE)")
        print("8. Delete Character (DELETE - Safe Mode)")
        print("9. List All Characters (EXTRA)")
        print("10. Add New Character (INSERT)")
        print("Q. Quit")
        
        choice = input("Select option: ").upper().strip()
        
        if choice == '1': req_1_selection(conn)
        elif choice == '2': req_2_projection(conn)
        elif choice == '3': req_3_aggregate(conn)
        elif choice == '4': req_4_threat_analysis(conn)
        elif choice == '5': req_5_prophecy_tracker(conn)
        elif choice == '6': req_6_insert_participation(conn)
        elif choice == '7': req_7_update_status(conn)
        elif choice == '8': req_8_delete_character(conn)
        elif choice == '9': req_9_list_all(conn)
        elif choice == '10': req_10_add_character(conn)
        elif choice == 'Q': 
            conn.close()
            break
        else: print("Invalid selection.")

if __name__ == "__main__":
    main()