import { useState, useEffect } from "react";
import { Line, Pie } from "react-chartjs-2";
import { motion } from "framer-motion";
import "chart.js/auto";

function App() {

  const [page, setPage] = useState("dashboard");
  const [loading, setLoading] = useState(false);

  const [loggedIn, setLoggedIn] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [age, setAge] = useState("");
  const [sms, setSms] = useState("");
  const [days, setDays] = useState("");

  const [result, setResult] = useState("");
  const [reason, setReason] = useState("");
  const [data, setData] = useState({});
  const [history, setHistory] = useState([]);

  // LOGIN
  const login = async () => {
    setLoading(true);
    const res = await fetch("http://127.0.0.1:5000/api/login", {
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body: JSON.stringify({username, password})
    });

    const d = await res.json();
    setLoading(false);

    if(d.error) return alert(d.error);

    localStorage.setItem("token", "Bearer " + d.token);
    setLoggedIn(true);
  };

  const fetchDashboard = () => {
    fetch("http://127.0.0.1:5000/api/dashboard", {
      headers:{Authorization: localStorage.getItem("token")}
    })
    .then(res=>res.json())
    .then(d=>{
      setData(d);
      setHistory(d.history || []);
    });
  };

  useEffect(()=>{
    if(loggedIn) fetchDashboard();
  },[loggedIn]);

  // PREDICT
  const predict = async () => {
    setLoading(true);

    const res = await fetch("http://127.0.0.1:5000/api/predict", {
      method:"POST",
      headers:{
        "Content-Type":"application/json",
        Authorization: localStorage.getItem("token")
      },
      body: JSON.stringify({
        age:Number(age),
        sms:Number(sms),
        days:Number(days)
      })
    });

    const d = await res.json();
    setLoading(false);

    if(d.error) return alert(d.error);

    setResult(d.prediction ? "❌ No-show" : "✅ Attend");
    setReason(d.reason);
    fetchDashboard();
  };

  const download = () => {
    fetch("http://127.0.0.1:5000/api/report", {
      headers:{Authorization: localStorage.getItem("token")}
    })
    .then(res=>res.blob())
    .then(blob=>{
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "report.pdf";
      a.click();
    });
  };

  if(!loggedIn){
    return (
      <div style={loginContainer}>
        <motion.div initial={{scale:0.8}} animate={{scale:1}} style={loginBox}>
          <h2 style={{color:"#ff4d4f"}}>HealthAI</h2>
          <input placeholder="Username" onChange={e=>setUsername(e.target.value)} style={input}/>
          <input type="password" placeholder="Password" onChange={e=>setPassword(e.target.value)} style={input}/>
          <button onClick={login} style={btn}>Login</button>
          {loading && <p>Loading...</p>}
        </motion.div>
      </div>
    );
  }

  return (
    <div style={{display:"flex"}}>

      {/* SIDEBAR */}
      <div style={sidebar}>
        <h2 style={{color:"#ff4d4f"}}>HealthAI</h2>

        <p style={menu(page==="dashboard")} onClick={()=>setPage("dashboard")}>📊 Dashboard</p>
        <p style={menu(page==="report")} onClick={()=>setPage("report")}>📄 Reports</p>
        <p onClick={()=>{localStorage.clear(); window.location.reload();}}>🚪 Logout</p>
      </div>

      {/* MAIN */}
      <div style={main}>

        {loading && <div style={loader}>⏳ Processing...</div>}

        {page === "dashboard" && (
          <motion.div initial={{opacity:0}} animate={{opacity:1}}>

            <h1 style={title}>Dashboard Overview</h1>

            {/* CARDS */}
            <div style={grid3}>
              <div style={card}><p>Total</p><h2>{data.total||0}</h2></div>
              <div style={card}><p>No-show</p><h2>{data.no_show||0}</h2></div>
              <div style={card}><p>Attend</p><h2>{data.attend||0}</h2></div>
            </div>

            <div style={gridMain}>

              {/* LEFT */}
              <div>

                <div style={box}>
                  <h3>Prediction</h3>
                  <input placeholder="Age" onChange={e=>setAge(e.target.value)} style={input}/>
                  <input placeholder="SMS" onChange={e=>setSms(e.target.value)} style={input}/>
                  <input placeholder="Days" onChange={e=>setDays(e.target.value)} style={input}/>
                  <button onClick={predict} style={btn}>Predict</button>

                  <h3>{result}</h3>
                  <p>{reason}</p>
                </div>

                <div style={box}>
                  <h3>History</h3>
                  <table style={table}>
                    <tbody>
                      {history.map((h,i)=>(
                        <tr key={i}>
                          <td>{h.age}</td>
                          <td>{h.sms}</td>
                          <td>{h.days}</td>
                          <td>{h.prediction?"No-show":"Attend"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

              </div>

              {/* RIGHT */}
              <div>
                <div style={box}>
                  <Pie data={{
                    labels:["Attend","No-show"],
                    datasets:[{data:[data.attend||0,data.no_show||0]}]
                  }}/>
                </div>

                <div style={box}>
                  <Line data={{
                    labels:data.trend?.map((_,i)=>i+1)||[],
                    datasets:[{data:data.trend||[]}]
                  }}/>
                </div>
              </div>

            </div>

          </motion.div>
        )}

        {page === "report" && (
          <div style={box}>
            <h2>Download Report</h2>
            <button onClick={download} style={btn}>Download PDF</button>
          </div>
        )}

      </div>
    </div>
  );
}

/* STYLES */
const sidebar={width:"220px",background:"#111",color:"white",padding:"20px"};
const main={flex:1,padding:"20px",background:"#f5f7fa"};
const menu=(a)=>({padding:"10px",background:a?"#ff4d4f":"",cursor:"pointer"});
const box={background:"white",padding:"20px",borderRadius:"10px",marginBottom:"20px"};
const grid3={display:"grid",gridTemplateColumns:"repeat(3,1fr)",gap:"20px"};
const gridMain={display:"grid",gridTemplateColumns:"2fr 1fr",gap:"20px"};
const card={background:"white",padding:"20px",borderRadius:"10px"};
const input={width:"100%",padding:"10px",margin:"5px 0"};
const btn={padding:"10px",background:"#ff4d4f",color:"white",border:"none",width:"100%"};
const table={width:"100%"};
const title={marginBottom:"20px"};
const loader={background:"#fff3cd",padding:"10px"};

const loginContainer={display:"flex",justifyContent:"center",alignItems:"center",height:"100vh"};
const loginBox={background:"white",padding:"30px",borderRadius:"10px"};

export default App;