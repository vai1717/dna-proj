/* Project Phase 4: Schema Creation
   Mini-World: DHARMA-Net (Ramayana)
   Based on Phase 3 3NF Normalization
*/

DROP DATABASE IF EXISTS dharma_net_db;
CREATE DATABASE dharma_net_db;
USE dharma_net_db;

-- 1. LINEAGE
CREATE TABLE LINEAGE (
    lineage_id INT AUTO_INCREMENT PRIMARY KEY,
    lname VARCHAR(100) NOT NULL UNIQUE
);

-- 2. LOCATION (New 3NF table)
CREATE TABLE LOCATION (
    location_id INT AUTO_INCREMENT PRIMARY KEY,
    kanda VARCHAR(100) NOT NULL,
    region VARCHAR(100),
    forest_name VARCHAR(100)
);

-- 3. ASTRA
CREATE TABLE ASTRA (
    astra_id INT AUTO_INCREMENT PRIMARY KEY,
    aname VARCHAR(100) NOT NULL UNIQUE,
    capabilities TEXT,
    counter_astra_id INT,
    FOREIGN KEY (counter_astra_id) REFERENCES ASTRA(astra_id) ON DELETE SET NULL
);

-- 4. KINGDOM (Ruler ID nullable initially)
CREATE TABLE KINGDOM (
    kingdom_id INT AUTO_INCREMENT PRIMARY KEY,
    kname VARCHAR(100) NOT NULL UNIQUE,
    ruler_id INT
);

-- 5. CHARACTERS
CREATE TABLE CHARACTERS (
    character_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    status ENUM('Alive', 'Deceased', 'Mortally Wounded', 'Immortal') DEFAULT 'Alive',
    dharma_score INT DEFAULT 50,
    lineage_id INT,
    race ENUM('Deva', 'Human', 'Rakshasa', 'Vanara', 'Rishi') NOT NULL,
    celestial_domain VARCHAR(100),
    kingdom_id INT,
    shapeshifting_ability BOOLEAN,
    special_ability VARCHAR(255),
    FOREIGN KEY (lineage_id) REFERENCES LINEAGE(lineage_id),
    FOREIGN KEY (kingdom_id) REFERENCES KINGDOM(kingdom_id) ON DELETE SET NULL
);

-- Add Circular Foreign Key for Kingdom Ruler
ALTER TABLE KINGDOM 
ADD CONSTRAINT fk_ruler 
FOREIGN KEY (ruler_id) REFERENCES CHARACTERS(character_id) ON DELETE SET NULL;

-- 6. CHARACTER_ALIAS
CREATE TABLE CHARACTER_ALIAS (
    character_id INT,
    alias_name VARCHAR(100),
    PRIMARY KEY (character_id, alias_name),
    FOREIGN KEY (character_id) REFERENCES CHARACTERS(character_id) ON DELETE CASCADE
);

-- 7. BOON_CURSE
CREATE TABLE BOON_CURSE (
    boon_curse_id INT AUTO_INCREMENT PRIMARY KEY,
    description TEXT NOT NULL,
    character_id INT,
    FOREIGN KEY (character_id) REFERENCES CHARACTERS(character_id) ON DELETE CASCADE
);

-- 8. ARMY_UNIT
CREATE TABLE ARMY_UNIT (
    unit_id INT AUTO_INCREMENT PRIMARY KEY,
    kingdom_id INT NOT NULL,
    unit_name VARCHAR(100),
    commander_id INT,
    FOREIGN KEY (kingdom_id) REFERENCES KINGDOM(kingdom_id) ON DELETE CASCADE,
    FOREIGN KEY (commander_id) REFERENCES CHARACTERS(character_id) ON DELETE SET NULL
);

-- 9. ASTRA_WIELDER
CREATE TABLE ASTRA_WIELDER (
    character_id INT,
    astra_id INT,
    PRIMARY KEY (character_id, astra_id),
    FOREIGN KEY (character_id) REFERENCES CHARACTERS(character_id) ON DELETE CASCADE,
    FOREIGN KEY (astra_id) REFERENCES ASTRA(astra_id) ON DELETE CASCADE
);

-- 10. MAJOR_EVENT
CREATE TABLE MAJOR_EVENT (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    event_name VARCHAR(255) NOT NULL,
    kingdom_id INT,
    location_id INT,
    FOREIGN KEY (kingdom_id) REFERENCES KINGDOM(kingdom_id),
    FOREIGN KEY (location_id) REFERENCES LOCATION(location_id)
);

-- 11. BATTLE_PARTICIPANT
CREATE TABLE BATTLE_PARTICIPANT (
    character_id INT,
    event_id INT,
    status VARCHAR(50),
    PRIMARY KEY (character_id, event_id),
    FOREIGN KEY (character_id) REFERENCES CHARACTERS(character_id) ON DELETE CASCADE,
    FOREIGN KEY (event_id) REFERENCES MAJOR_EVENT(event_id) ON DELETE CASCADE
);

-- 12. ASTRA_DEVELOPMENT (Deployment)
-- Note: Strict Foreign Keys (No Cascade) to match Phase 3. 
-- Deletion is handled in Python App.
CREATE TABLE ASTRA_DEVELOPMENT (
    event_id INT,
    attacker_id INT,
    astra_id INT,
    target_id INT,
    PRIMARY KEY (event_id, attacker_id, astra_id, target_id),
    FOREIGN KEY (event_id) REFERENCES MAJOR_EVENT(event_id) ON DELETE CASCADE,
    FOREIGN KEY (attacker_id) REFERENCES CHARACTERS(character_id),
    FOREIGN KEY (astra_id) REFERENCES ASTRA(astra_id),
    FOREIGN KEY (target_id) REFERENCES CHARACTERS(character_id)
);