import { MongoClient } from "mongodb";

const defaultUri =
  "mongodb+srv://rahulgawade360_db_user:rahul@cluster0.s6uqxwl.mongodb.net/?appName=Cluster0";

const uri = process.env.MONGO_URI || defaultUri;

let client;
let clientPromise;

if (process.env.NODE_ENV === "development") {
  if (!global._mongoClientPromise) {
    client = new MongoClient(uri, {
      maxPoolSize: 10,
    });
    global._mongoClientPromise = client.connect();
  }
  clientPromise = global._mongoClientPromise;
} else {
  client = new MongoClient(uri, {
    maxPoolSize: 10,
  });
  clientPromise = client.connect();
}

export default clientPromise;
