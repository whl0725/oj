import axios from "../../utils/request.js"
const base_URL = "http://localhost:8000"
const api = {
    submitloginform(from) {
        return axios.post("/user/login/", from)
    }
}

export default api;