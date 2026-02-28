// MongoDB Playground
// Use Ctrl+Space inside a snippet or a string literal to trigger completions.

// First switch to admin database
use('admin');

// Create admin user first
db.createUser({
    user: "mongoAdmin",
    pwd: "AdminPass123!",
    roles: ["userAdminAnyDatabase", "dbAdminAnyDatabase"]
});

// Switch to our application database
use('web_forensics');

// Create application database and collection
db.createCollection('logs');

// Create application user
db.createUser({
    user: "webadmin",
    pwd: "StrongPassword123!",
    roles: [
        { role: "readWrite", db: "web_forensics" }
    ]
});

// Create indexes
db.logs.createIndex({ "timestamp": -1 });
db.logs.createIndex({ "attack_type": 1 });
db.logs.createIndex({ "attacker_ip": 1 });
