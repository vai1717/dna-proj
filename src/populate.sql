/* Project Phase 4: Data Population */

USE dharma_net_db;
SET FOREIGN_KEY_CHECKS = 0; 

-- 1. Lineages
INSERT INTO LINEAGE (lname) VALUES ('Suryavansha'), ('Pulastya'), ('Vanara Lineage');

-- 2. Locations
INSERT INTO LOCATION (kanda, region, forest_name) VALUES
('Ayodhya Kanda', 'Kosala', 'N/A'),
('Aranya Kanda', 'Dandaka', 'Dandaka Forest'),
('Sundara Kanda', 'Lanka', 'Ashoka Vatika'),
('Yuddha Kanda', 'Lanka', 'Battlefield of Lanka');

-- 3. Astras
INSERT INTO ASTRA (aname, capabilities, counter_astra_id) VALUES
('Brahmastra', 'Ultimate weapon of destruction.', NULL),
('Nagapasha', 'Binds target in venomous snakes.', NULL),
('Garudastra', 'Summons eagles to counter snakes.', NULL),
('Indrastra', 'Showers arrows from the sky.', NULL);

UPDATE ASTRA SET counter_astra_id = 3 WHERE aname = 'Nagapasha';

-- 4. Kingdoms
INSERT INTO KINGDOM (kname, ruler_id) VALUES ('Kosala', NULL), ('Lanka', NULL), ('Kishkindha', NULL);

-- 5. Characters
INSERT INTO CHARACTERS (name, status, dharma_score, lineage_id, race, kingdom_id, shapeshifting_ability, special_ability) VALUES
('Rama', 'Alive', 100, 1, 'Human', 1, NULL, NULL),
('Sita', 'Alive', 100, 1, 'Human', 1, NULL, NULL),
('Lakshmana', 'Alive', 95, 1, 'Human', 1, NULL, NULL),
('Ravana', 'Alive', 10, 2, 'Rakshasa', 2, TRUE, NULL),
('Hanuman', 'Alive', 99, 3, 'Vanara', 3, NULL, 'Size alteration, Flight'),
('Indrajit', 'Alive', 20, 2, 'Rakshasa', 2, TRUE, NULL),
('Vibhishana', 'Alive', 80, 2, 'Rakshasa', 2, TRUE, NULL),
('Sugriva', 'Alive', 85, 3, 'Vanara', 3, NULL, 'Super strength');

-- 6. Rulers
UPDATE KINGDOM SET ruler_id = 1 WHERE kname = 'Kosala';
UPDATE KINGDOM SET ruler_id = 4 WHERE kname = 'Lanka';
UPDATE KINGDOM SET ruler_id = 8 WHERE kname = 'Kishkindha';

-- 7. Aliases
INSERT INTO CHARACTER_ALIAS (character_id, alias_name) VALUES
(2, 'Vaidehi'), (2, 'Janaki'), (1, 'Raghava'), (4, 'Dashanana'), (6, 'Meghanada');

-- 8. Boons
INSERT INTO BOON_CURSE (description, character_id) VALUES
('Cannot be killed by Devas or Demons.', 4),
('Immortality.', 5),
('Sorcery and Invisibility.', 6);

-- 9. Units
INSERT INTO ARMY_UNIT (kingdom_id, unit_name, commander_id) VALUES
(3, 'Search Party South', 5),
(2, 'Aerial Defense', 6),
(1, 'Ayodhya Royal Guard', 3);

-- 10. Wielders
INSERT INTO ASTRA_WIELDER (character_id, astra_id) VALUES
(1, 1), (3, 4), (6, 2), (1, 3);

-- 11. Events
INSERT INTO MAJOR_EVENT (event_name, kingdom_id, location_id) VALUES
('Abduction of Sita', 1, 2),
('Battle of Lanka', 2, 4);

-- 12. Participants
INSERT INTO BATTLE_PARTICIPANT (character_id, event_id, status) VALUES
(1, 2, 'Engaged'), (4, 2, 'Engaged'), (6, 2, 'Engaged'), (5, 2, 'Engaged');

-- 13. Astra Development (Attack Log)
INSERT INTO ASTRA_DEVELOPMENT (event_id, attacker_id, astra_id, target_id) VALUES
(2, 6, 2, 1); -- Indrajit uses Nagapasha on Rama

SET FOREIGN_KEY_CHECKS = 1;