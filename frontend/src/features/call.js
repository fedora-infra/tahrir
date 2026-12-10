import { createApi, fetchBaseQuery } from "@reduxjs/toolkit/query/react";

import { userManager } from "../config/oidc.js";
import { API_BASE_URL } from "./util.js";

// Tags shared by every mutation that creates or deletes an averment: the
// badge history, the badge statistics, and the awarded person's profile
// change, and so do the recent awards, rankings, rarity statistics, and
// comparisons.
const avermentTags = ({ badge_id, username }) => [
  { type: "Averment", id: badge_id },
  { type: "Accolade", id: badge_id },
  { type: "Identity", id: username },
  "Granting",
  "Rankings",
  "Rarities",
  "Contrast",
];

export const callUnit = createApi({
  reducerPath: "callunit",
  baseQuery: fetchBaseQuery({
    baseUrl: API_BASE_URL + "/json/",
    prepareHeaders: async (headers) => {
      const user = await userManager.getUser();
      if (user && !user.expired) {
        headers.set("Authorization", `Bearer ${user.access_token}`);
      }
      return headers;
    },
  }),
  tagTypes: [
    "Identity",
    "Accolade",
    "AccoList",
    "LiveList",
    "DeadList",
    "Discover",
    "Category",
    "Rarities",
    "Averment",
    "Granting",
    "AccoladeSearch",
    "IdentitySearch",
    "QRInvite",
    "Sanction",
    "Campaign",
    "Contrast",
    "Rankings",
    "SeriesList",
    "AdminSeries",
  ],
  endpoints: (builder) => ({
    retrieveIdentity: builder.query({
      query: (identity) => ({
        url: `../api/users/${identity}`,
        method: "GET",
      }),
      providesTags: (result, error, username) => [{ type: "Identity", id: username }],
    }),
    retrieveAccolade: builder.query({
      query: (accolade) => ({
        url: `../api/badges/${accolade}`,
        method: "GET",
      }),
      providesTags: (result, error, accolade) => [{ type: "Accolade", id: accolade }],
    }),
    retrieveAccoList: builder.query({
      query: () => ({
        url: "../api/badges",
        method: "GET",
      }),
      providesTags: ["AccoList"],
    }),
    retrieveSeriesList: builder.query({
      query: () => ({
        url: "../api/series",
        method: "GET",
      }),
      providesTags: ["SeriesList"],
    }),
    retrieveUserSeries: builder.query({
      query: (identity) => ({
        url: `../api/series/${identity}`,
        method: "GET",
      }),
      providesTags: ["SeriesList"],
    }),
    retrieveAdminSeries: builder.query({
      query: () => ({
        url: "../api/admin/series",
        method: "GET",
      }),
      providesTags: ["AdminSeries"],
    }),
    creationSeries: builder.mutation({
      query: (seriesData) => ({
        url: "../api/admin/series",
        method: "POST",
        body: seriesData,
        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: ["AdminSeries", "SeriesList"],
    }),
    updationSeries: builder.mutation({
      query: ({ series_id, ...seriesData }) => ({
        url: `../api/admin/series/${series_id}`,
        method: "PUT",
        body: seriesData,
        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: ["AdminSeries", "SeriesList"],
    }),
    deletionSeries: builder.mutation({
      query: (series_id) => ({
        url: `../api/admin/series/${series_id}`,
        method: "DELETE",
      }),
      invalidatesTags: ["AdminSeries", "SeriesList"],
    }),
    additionMilestone: builder.mutation({
      query: ({ series_id, badge_id, position }) => ({
        url: `../api/admin/series/${series_id}/milestones`,
        method: "POST",
        body: { badge_id, position },
        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: ["AdminSeries", "SeriesList"],
    }),
    updationMilestone: builder.mutation({
      query: ({ series_id, milestone_id, position }) => ({
        url: `../api/admin/series/${series_id}/milestones/${milestone_id}`,
        method: "PUT",
        body: { position },
        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: ["AdminSeries", "SeriesList"],
    }),
    deletionMilestone: builder.mutation({
      query: ({ series_id, milestone_id }) => ({
        url: `../api/admin/series/${series_id}/milestones/${milestone_id}`,
        method: "DELETE",
      }),
      invalidatesTags: ["AdminSeries", "SeriesList"],
    }),
    retrieveLiveList: builder.query({
      query: () => ({
        url: "../api/badges",
        method: "GET",
        params: { legacy: "false" },
      }),
      providesTags: ["LiveList"],
    }),
    retrieveDeadList: builder.query({
      query: () => ({
        url: "../api/badges",
        method: "GET",
        params: { legacy: "true" },
      }),
      providesTags: ["DeadList"],
    }),
    retrieveDiscover: builder.query({
      query: (discover) => ({
        url: `search/${discover}`,
        method: "GET",
      }),
      providesTags: (result, error, discover) => [{ type: "Discover", id: discover }],
    }),
    retrieveRarities: builder.query({
      query: (rarities) => `rarities/${rarities}`,
      providesTags: (result, error, rarities) => [{ type: "Rarities", id: rarities }],
    }),
    retrieveCategory: builder.query({
      query: (category) => ({
        url: `../api/badges/category/${category}`,
        method: "GET",
      }),
      providesTags: (result, error, category) => [{ type: "Category", id: category }],
    }),
    retrieveRankings: builder.query({
      query: ({ y, w, m, d, begin = 0, limit = 200 } = {}) => {
        let link = "../api/rankings";
        if (y) {
          link += `/y/${y}`;
          if (m) {
            link += `/m/${m}`;
            if (d) {
              link += `/d/${d}`;
              if (w) {
                link += `/week`;
              }
            }
          }
        }
        return {
          url: link,
          method: "GET",
          params: { begin, limit },
        };
      },
      providesTags: ["Rankings"],
    }),
    retrieveAverment: builder.query({
      query: ({ accolade, begin = 0, limit = 100 } = {}) => ({
        url: `../api/assertions/${accolade}`,
        method: "GET",
        params: { begin, limit },
      }),
      providesTags: (result, error, { accolade }) => [{ type: "Averment", id: accolade }],
    }),
    retrieveGranting: builder.query({
      query: ({ begin = 0, limit } = {}) => {
        const params = { begin };
        if (limit !== undefined) {
          params.limit = limit;
        }
        return {
          url: "../api/assertions",
          method: "GET",
          params,
        };
      },
      providesTags: ["Granting"],
    }),
    creationAccolade: builder.mutation({
      query: (badgeData) => ({
        url: "../api/admin/badges",
        method: "POST",
        body: badgeData,

        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: [
        "AccoList",
        "LiveList",
        "Category",
        "Discover",
        "AccoladeSearch",
        // A new badge changes the total badge count shown on profile comparisons
        "Identity",
        "Contrast",
      ],
    }),
    creationAverment: builder.mutation({
      query: (assertionData) => ({
        url: "../api/admin/assertions",
        method: "POST",
        body: assertionData,

        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: (result, error, arg) => avermentTags(arg), // Reload averment dependent data on creation
    }),
    deletionAverment: builder.mutation({
      query: ({ badge_id, username }) => ({
        url: "../api/admin/assertions",
        method: "DELETE",
        body: { badge_id, username },

        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: (result, error, arg) => avermentTags(arg), // Reload averment dependent data on deletion
    }),
    lookupAccolade: builder.query({
      query: (arg) => {
        const searchString = typeof arg === "string" ? arg : arg.searchString;
        const searchLegacy = typeof arg === "string" ? false : arg.searchLegacy || false;
        return {
          url: `../api/badges/search/${encodeURIComponent(searchString)}`,
          params: searchLegacy ? { debar: "true" } : {},
          method: "GET",
        };
      },
      providesTags: (result, error, arg) => {
        const searchString = typeof arg === "string" ? arg : arg.searchString;
        return [{ type: "AccoladeSearch", id: searchString }];
      },
    }),
    lookupIdentity: builder.query({
      query: (searchString) => ({
        url: `../api/users/search/${encodeURIComponent(searchString)}`,
        method: "GET",
      }),
      providesTags: (result, error, searchString) => [{ type: "IdentitySearch", id: searchString }],
    }),
    creationQRInvite: builder.mutation({
      query: (invitationData) => ({
        url: "../api/admin/invitations",
        method: "POST",
        body: invitationData,

        headers: {
          "Content-Type": "application/json",
        },
      }),
      // Reload the invitations and campaign of the invitation owner
      invalidatesTags: (result, error, { issuer_email }) => [
        { type: "QRInvite", id: issuer_email },
        { type: "Campaign", id: issuer_email },
      ],
    }),
    deletionQRInvite: builder.mutation({
      query: (invitationId) => ({
        url: "../api/admin/invitations",
        method: "DELETE",
        body: { invitation_id: invitationId },

        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: ["QRInvite", "Campaign"], // Reload QRInvite and Campaign on deletion
    }),
    retrieveQRInvite: builder.query({
      query: (username) => ({
        url: `../api/admin/invitations/${username}`,
        method: "GET",
      }),
      providesTags: (result, error, username) => [{ type: "QRInvite", id: username }],
    }),
    updationAccolade: builder.mutation({
      query: ({ accolade, filldata }) => ({
        url: `../api/admin/badges/${accolade}`,
        method: "PUT",
        body: filldata,

        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: (result, error, { accolade }) => [
        { type: "Accolade", id: accolade },
        "AccoList",
        "LiveList",
        "DeadList",
        "Category",
        "Discover",
        "AccoladeSearch",
        "Rarities",
        "Identity",
        "Granting",
        "Contrast",
        "Campaign",
        "QRInvite",
        "Sanction",
      ],
    }),
    retrieveAuthList: builder.query({
      query: (identity) => ({
        url: `../api/authorizations/${identity}`,
        method: "GET",
      }),
      providesTags: (result, error, username) => [{ type: "Sanction", id: username }],
    }),
    creationSanction: builder.mutation({
      query: (sanctionData) => ({
        url: "../api/admin/authorization",
        method: "POST",
        body: sanctionData,

        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: (result, error, { user }) => [{ type: "Sanction", id: user }], // Reload Sanction on creation
    }),
    deletionSanction: builder.mutation({
      query: ({ badge_id, user }) => ({
        url: "../api/admin/authorization",
        method: "DELETE",
        body: { badge_id, user },

        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: (result, error, { user }) => [{ type: "Sanction", id: user }], // Reload Sanction on deletion
    }),
    creationIdentity: builder.mutation({
      query: (userData) => ({
        url: "../api/admin/users",
        method: "POST",
        body: userData,

        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: [
        "IdentitySearch",
        "Discover",
        // A new person changes the person count used in comparisons
        "Identity",
        "Accolade",
        "Rarities",
        "Contrast",
      ],
    }),
    updationIdentity: builder.mutation({
      query: ({ user_id, filldata }) => ({
        url: `../api/admin/users/${user_id}`,
        method: "PUT",
        body: filldata,

        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: (result, error, { user_id }) => [
        { type: "Identity", id: user_id },
        "IdentitySearch",
        "Discover",
        // An avatar change refreshes the portraits served by these endpoints
        "Accolade",
        "Averment",
        "Granting",
        "Rankings",
        "Contrast",
      ],
    }),
    retrieveCampaign: builder.query({
      query: (username) => ({
        url: `../api/invitations/${username}`,
        method: "GET",
      }),
      providesTags: (result, error, username) => [{ type: "Campaign", id: username }],
    }),
    retrieveContrast: builder.query({
      query: ({ id_a, id_b }) => ({
        url: `../api/users/diff/${id_a}/${id_b}`,
        method: "GET",
      }),
      providesTags: (result, error, arg) => [{ type: "Contrast", id: `${arg.id_a}-${arg.id_b}` }],
    }),
    toggleIdentityOptOut: builder.mutation({
      query: ({ user_id, opt_out }) => ({
        url: `../api/admin/users/${user_id}/opt_out`,
        method: "PUT",
        body: { opt_out },

        headers: {
          "Content-Type": "application/json",
        },
      }),
      invalidatesTags: (result, error, { user_id }) => [
        { type: "Identity", id: user_id },
        "IdentitySearch",
        "Discover",
        // Opted out users disappear from search results, rankings, and comparisons
        "Rankings",
        "Contrast",
      ],
    }),
    affirmInvitation: builder.mutation({
      query: (invitationId) => ({
        url: `../api/invitations/${invitationId}/claim`,
        method: "GET",
      }),
      // The claimed badge is unknown here, so invalidate broadly instead of by identifier
      invalidatesTags: ["Identity", "Averment", "Accolade", "Granting", "Rankings", "Rarities", "Contrast"],
    }),
  }),
});

export const {
  useRetrieveIdentityQuery,
  useRetrieveAccoladeQuery,
  useRetrieveAccoListQuery,
  useRetrieveSeriesListQuery,
  useRetrieveUserSeriesQuery,
  useRetrieveAdminSeriesQuery,
  useCreationSeriesMutation,
  useUpdationSeriesMutation,
  useDeletionSeriesMutation,
  useAdditionMilestoneMutation,
  useUpdationMilestoneMutation,
  useDeletionMilestoneMutation,
  useRetrieveLiveListQuery,
  useRetrieveDeadListQuery,
  useRetrieveDiscoverQuery,
  useRetrieveCategoryQuery,
  useRetrieveRaritiesQuery,
  useRetrieveRankingsQuery,
  useRetrieveAvermentQuery,
  useRetrieveGrantingQuery,
  useRetrieveQRInviteQuery,
  useCreationAccoladeMutation,
  useCreationAvermentMutation,
  useDeletionAvermentMutation,
  useLookupAccoladeQuery,
  useLookupIdentityQuery,
  useCreationQRInviteMutation,
  useDeletionQRInviteMutation,
  useUpdationAccoladeMutation,
  useRetrieveAuthListQuery,
  useCreationSanctionMutation,
  useDeletionSanctionMutation,
  useCreationIdentityMutation,
  useUpdationIdentityMutation,
  useRetrieveCampaignQuery,
  useRetrieveContrastQuery,
  useToggleIdentityOptOutMutation,
  useAffirmInvitationMutation,
} = callUnit;
export default callUnit.reducer;
